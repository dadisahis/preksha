"""Bounded interpretation, one financial tool, and grounded narration."""
import logging
import re
import json

from pydantic import ValidationError

import httpx
from sarvamai.core import ApiError
from decimal import Decimal
from string import Formatter
from uuid import UUID, uuid4
from unicodedata import category as unicode_category

from app.tools.breakdown import MonthlyScope
from app.schemas.conversation import InterpreterReply, Presentation, MonthlyPlan
from app.prompts import interpreter_prompt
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

    async def _reply(self, request, context):
        messages = [{"role": "system", "content": interpreter_prompt(context)},
                    *[m.model_dump() for m in request.history],
                    {"role": "user", "content": request.text}]
        output = await self.gateway.complete_json(messages, InterpreterReply.model_json_schema())
        return InterpreterReply.model_validate(output).answer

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
            "previous_filters": request.previous_scope.model_dump(mode="json", exclude={"operation"}) if request.previous_scope else None,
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
        if request.previous_scope:
            # Prior prose helps resolve references; repeat the latest task at the planning boundary.
            messages[0]["content"] += "\nUse previous_filters only for dates and category. Choose the operation from the latest user message. A request for a maximum, highest or most expensive month requires highest_month."
        interpreted, plan = await self._interpret(messages)
        # For a standalone ranking follow-up, the prior filters and requested operation
        # are both explicit. Avoid replaying the preceding discovery operation.
        if request.previous_scope and re.fullmatch(
            r"which (?:one |month |of (?:those|these)(?: months)? )?"
            r"(?:was|is|had) (?:the )?(?:highest|most)(?: spending)?[?!.]*",
            request.text.strip(), flags=re.IGNORECASE,
        ):
            plan = MonthlyPlan(action="spending_breakdown", operation="highest_month",
                               reuse_scope=True, display="table", category=None)
            interpreted.plan.period = None
        response_language = interpreted.language
        script_style = interpreted.script_style
        reply_context = {"language": response_language, "script_style": script_style}
        if plan.action == "respond":
            answer = await self._reply(request, {**reply_context, "intent": plan.kind,
                                                 "available_tools": context["available_tools"]})
            return ConversationResponse(id=uuid4(), status="answered", answer=answer,
                reference_date=request.reference_date, language=response_language)
        if plan.action == "clarify":
            return ConversationResponse(id=uuid4(), status="clarification",
                answer=plan.clarification_question, reference_date=request.reference_date,
                language=response_language)
        tool_context = ToolContext(user_id, reference_date=request.reference_date)
        if plan.action == "financial_report":
            previous = request.previous_scope if plan.reuse_scope else None
            start = previous.start_date if previous else None
            end = previous.end_date if previous else None
            if interpreted.plan.period:
                dates = await self.registry.execute("resolve_date_range", interpreted.plan.model_dump(
                    mode="json", include=set(DateQuery.model_fields)), tool_context)
                start, end = dates.start_date, dates.end_date
            args = plan.model_dump(exclude={"action", "display", "reuse_scope"})
            if previous and plan.category is None:
                args["category"] = previous.category
            result = await self.registry.execute("financial_report", {
                **args, "start_date":start, "end_date":end, "account_ids":request.account_ids}, tool_context)
            def formatted(value):
                return str(value) if result.unit == "count" else f"INR {Decimal(value)/100:,.2f}"
            facts = ", ".join(f"{row.label.replace('_',' ')}: {formatted(row.value)}" for row in result.rows)
            facts = f"{facts}. Total: {formatted(result.total)}" if facts else ""
            status = "generated"
            try:
                template = await self._reply(request, {**reply_context, "intent":"grouped report",
                    "instructions":"Use {result} once for the computed report.", "empty":not result.rows,
                    "dimension":plan.dimension, "measure":plan.measure})
                if (result.rows and template.count("{result}") != 1) or any(c.isdigit() for c in template):
                    raise ValueError("Ungrounded report narration")
                answer = template.replace("{result}", facts)
            except (ValueError, ApiError, httpx.HTTPError, TimeoutError):
                answer, status = facts or "No matching recorded expenses.", "fallback"
            return ConversationResponse(id=uuid4(), status="answered", answer=answer, report=result,
                reference_date=request.reference_date, language=response_language, narration_status=status,
                scope=MonthlyScope(operation="monthly_totals", category=args["category"], start_date=start, end_date=end),
                presentation=Presentation(type=plan.display or "table", dataset="report", x_key="label",
                                          y_key="value", unit=result.unit))
        if plan.action == "spending_breakdown":
            previous = request.previous_scope if plan.reuse_scope else None
            start = previous.start_date if previous else None
            end = previous.end_date if previous else None
            category = plan.category if plan.category is not None else (previous.category if previous else None)
            if interpreted.plan.period:
                bounds = await self.registry.execute("resolve_date_range", interpreted.plan.model_dump(
                    mode="json", include=set(DateQuery.model_fields)), tool_context)
                start, end = bounds.start_date, bounds.end_date
            scope = MonthlyScope(operation=plan.operation, category=category, start_date=start, end_date=end)
            result = await self.registry.execute("spending_breakdown", {
                **scope.model_dump(mode="json"), "account_ids": request.account_ids}, tool_context)
            labels = [row.month.strftime("%B %Y") for row in result.rows]
            if plan.operation != "list_months":
                labels = [f"{label} (INR {Decimal(row.net_paise) / 100:,.2f})"
                          for label, row in zip(labels, result.rows)]
            facts = ", ".join(labels)
            status = "generated"
            try:
                template = await self._reply(request, {**reply_context, "intent": plan.operation,
                                                       "empty": not result.rows})
                if result.rows and template.count("{result}") != 1:
                    raise ValueError("Missing computed monthly result")
                if any(char.isdigit() for char in template):
                    raise ValueError("Unexpected numerical claim")
                answer = template.replace("{result}", facts)
            except (ValueError, ApiError, httpx.HTTPError, TimeoutError):
                answer = facts or "No matching recorded expenses."
                status = "fallback"
            return ConversationResponse(id=uuid4(), status="answered", answer=answer, scope=scope,
                monthly=result, reference_date=request.reference_date, language=response_language,
                narration_status=status, presentation=Presentation(type=plan.display or "table",
                    dataset="months", x_key="month", y_key="net_paise") if result.rows else None)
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
            spending=summary, narration_status=narration_status,
            scope=MonthlyScope(operation="monthly_totals", category=plan.category,
                               start_date=resolved.start_date, end_date=resolved.end_date),
            presentation=Presentation(type="table", dataset="evidence", x_key="occurred_on",
                                      y_key="amount_paise") if summary.evidence else None)
