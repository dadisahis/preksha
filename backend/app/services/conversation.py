"""Bounded interpretation, one financial tool, and grounded narration."""
import logging
import json

from pydantic import ValidationError

import httpx
from sarvamai.core import ApiError
from decimal import Decimal
from string import Formatter
from uuid import UUID, uuid4
from unicodedata import category as unicode_category

from app.categories import SpendingCategory, SpendingGroup
from app.dates import DatePeriod, DateQuery
from app.providers.sarvam import SarvamGateway, StructuredResponseError
from app.prompts import (
    NARRATION_REQUEST, fallback_narration, narration_prompt, planning_prompt,
    interpretation_repair_prompt,
)
from app.repositories.financial import FinancialRepository
from app.schemas.conversation import (
    ConversationPlan, ConversationRequest, ConversationResponse, Narration,
)
from app.schemas.spending import SpendingSummary, SpendingSummaryRequest
from app.tools.registry import ToolContext, ToolRegistry


logger = logging.getLogger(__name__)


def render_narration(template: str, summary: SpendingSummary) -> str:
    """Financial figures enter the sentence through validated placeholders only."""
    fields = {
        "category": summary.category.value.replace("_", " ") if summary.category is not None else "total spending",
        "net_spent": "INR " + format(Decimal(summary.net_spent_paise) / 100, ",.2f"),
        "gross_spent": "INR " + format(Decimal(summary.gross_spent_paise) / 100, ",.2f"),
        "refunds": "INR " + format(Decimal(summary.refunds_paise) / 100, ",.2f"),
        "transaction_count": str(summary.transaction_count),
        "period": f"{summary.start_date.isoformat()} – {summary.end_date.isoformat()}",
    }
    # Accept the two common placeholder spellings, with the same fixed field allowlist.
    for name in fields:
        template = template.replace("{{" + name + "}}", "{" + name + "}")
    used = set()
    for literal, name, spec, conversion in Formatter().parse(template):
        if any(character.isdigit() for character in literal):
            raise ValueError("Narration must use placeholders for numbers")
        if name is not None:
            if name not in fields or spec or conversion:
                raise ValueError("Unsupported narration placeholder")
            used.add(name)
    required = {"net_spent", "period"}
    if summary.refunds_paise:
        required.update(("gross_spent", "refunds"))
    if not required.issubset(used):
        raise ValueError("Narration is missing computed facts")
    rendered = template.format_map(fields)
    if "{" in rendered or "}" in rendered:
        raise ValueError("Narration contains unresolved placeholders")
    return rendered


def validate_narration_language(template: str, language: str, script_style: str) -> None:
    """Reject English-only narration when native-script output was requested."""
    blocks = {
        "hi-IN": (0x0900, 0x097F), "mr-IN": (0x0900, 0x097F),
        "bn-IN": (0x0980, 0x09FF), "pa-IN": (0x0A00, 0x0A7F),
        "gu-IN": (0x0A80, 0x0AFF), "od-IN": (0x0B00, 0x0B7F),
        "ta-IN": (0x0B80, 0x0BFF), "te-IN": (0x0C00, 0x0C7F),
        "kn-IN": (0x0C80, 0x0CFF), "ml-IN": (0x0D00, 0x0D7F),
    }
    if script_style == "native" and language in blocks:
        lower, upper = blocks[language]
        if not any(lower <= ord(char) <= upper and unicode_category(char).startswith("L")
                   for char in template):
            raise ValueError("Narration did not use the requested native script")


class ConversationService:
    def __init__(self, gateway: SarvamGateway, registry: ToolRegistry, session_factory):
        self.gateway = gateway
        self.registry = registry
        self.session_factory = session_factory

    async def _interpret(self, messages):
        schema = ConversationPlan.model_json_schema()
        for attempt in range(2):
            output = None
            try:
                output = await self.gateway.complete_json(messages, schema)
                interpreted = ConversationPlan.model_validate(output)
                return interpreted, interpreted.plan.to_action()
            except (ValidationError, StructuredResponseError) as error:
                if isinstance(error, ValidationError):
                    issues = [{"location": list(item["loc"]), "type": item["type"]}
                              for item in error.errors(include_input=False, include_context=False)]
                else:
                    issues = [{"type": type(error).__name__, "reason": str(error)}]
                logger.warning("Conversation interpretation rejected (attempt %s/2): %s",
                               attempt + 1, issues)
                if attempt == 1:
                    raise
                messages = list(messages)
                if output is not None:
                    messages.append({"role": "assistant", "content": json.dumps(output, ensure_ascii=False)})
                messages.append({"role": "system", "content": interpretation_repair_prompt(issues)})

    async def answer(self, user_id: UUID, request: ConversationRequest) -> ConversationResponse:
        # Close the database transaction before any model request.
        async with self.session_factory() as session:
            repository = FinancialRepository(session)
            if await repository.user(user_id) is None:
                raise LookupError("User not found")
            if request.account_ids:
                accounts = await repository.spending_accounts(user_id, request.account_ids)
                if len(accounts) != len(request.account_ids):
                    raise LookupError("Account not found")
                if any(account.currency_code != "INR" for account in accounts):
                    raise ValueError("Selected accounts must use INR")

        context = {
            "reference_date": request.reference_date.isoformat(),
            "supported_date_periods": [period.value for period in DatePeriod],
            "language_mode": request.language_mode,
            "language_preference": request.language,
            "script_preference": request.script_style,
            "has_selected_accounts": bool(request.account_ids),
            "available_tools": self.registry.catalogue(),
            "categories": [category.value for category in SpendingCategory],
            "category_groups": [group.value for group in SpendingGroup],
        }
        messages = [
            {"role": "system", "content": planning_prompt(context)},
            *[message.model_dump() for message in request.history],
            {"role": "user", "content": request.text},
        ]
        interpreted, plan = await self._interpret(messages)
        response_language = interpreted.language
        script_style = interpreted.script_style
        if plan.action == "respond":
            return ConversationResponse(id=uuid4(), status="answered", answer=plan.answer,
                reference_date=request.reference_date, language=response_language)
        if plan.action == "clarify":
            return ConversationResponse(id=uuid4(), status="clarification",
                answer=plan.clarification_question, reference_date=request.reference_date,
                language=response_language)
        tool_context = ToolContext(user_id, reference_date=request.reference_date)
        resolved = await self.registry.execute(
            "resolve_date_range",
            plan.model_dump(mode="json", include=set(DateQuery.model_fields)),
            tool_context,
        )
        tool_request = SpendingSummaryRequest(
            category=plan.category, start_date=resolved.start_date,
            end_date=resolved.end_date, account_ids=request.account_ids)
        summary = await self.registry.execute(
            "spending_summary", tool_request.model_dump(mode="json"), tool_context)
        facts = {
            "category": summary.category.value if summary.category is not None else None,
            "has_matches": summary.transaction_count > 0,
            "has_refunds": summary.refunds_paise > 0,
            "negative_net": summary.net_spent_paise < 0,
            "language": response_language, "script_style": script_style,
        }
        narration_status = "generated"
        try:
            narration = Narration.model_validate(await self.gateway.complete_json(
                [{"role": "system", "content": narration_prompt(facts)},
                 {"role": "user", "content": NARRATION_REQUEST}],
                Narration.model_json_schema()))
            validate_narration_language(narration.template, response_language, script_style)
            answer = render_narration(narration.template, summary)
        except (ValueError, ApiError, httpx.HTTPError, TimeoutError, IndexError) as error:
            logger.warning("Spending narration unavailable (%s)", type(error).__name__)
            # Preserve verified results when explanation generation is unavailable.
            narration_status = "fallback"
            answer = render_narration(
                fallback_narration(response_language, script_style), summary)
        return ConversationResponse(
            id=uuid4(), status="answered", answer=answer, reference_date=request.reference_date, language=response_language,
            spending=summary, narration_status=narration_status)
