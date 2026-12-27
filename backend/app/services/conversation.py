"""Bounded interpretation, one financial tool, and grounded narration."""
from collections import OrderedDict
import logging
import re
import json

from pydantic import ValidationError

import httpx
from sarvamai.core import ApiError
from decimal import Decimal
from string import Formatter
from typing import get_args
from uuid import UUID, uuid4
from unicodedata import category as unicode_category

from app.services.financial_query import Granularity, METRICS, query_catalogue
from app.services.answer_details import follow_ups, suggested_question, verify
from app.services.visualization import spending_components, spending_execution, translated_components
from app.tools.visualization import ViewContext, display_command
from app.prompts import view_message, date_clarification, report_clarification
from app.tools.report import ReportResult
from app.tools.breakdown import MonthlyScope
from app.schemas.conversation import ChangeVisualization, InterpreterReply, Presentation, PlanningDecision
from app.prompts import extraction_prompt, interpreter_prompt
from app.categories import SpendingCategory, SpendingGroup
from app.dates import DatePeriod, DateQuery
from app.providers.sarvam import SarvamGateway, StructuredResponseError
from app.prompts import (
    NARRATION_REQUEST, fallback_narration, narration_prompt, planning_prompt,
    interpretation_repair_prompt, report_fallback, report_prompt, REPORT_REQUEST,
)
from app.repositories.financial import FinancialRepository
from app.schemas.conversation import (
    ConversationPlan, ConversationRequest, ConversationResponse, TurnExtraction, Narration, VerificationStep,
)
from app.schemas.spending import SpendingSummary, SpendingSummaryRequest
from app.tools.registry import ToolContext, ToolRegistry


logger = logging.getLogger(__name__)


def unsupported_filters(decision, text, previous, prior):
    """Check new report filters against the question before a tool can run."""
    missing = []
    for field in ("category", "account_kind", "payment_channel"):
        value = getattr(decision, field)
        if value is None:
            continue
        if decision.reuse_scope and any(
            getattr(scope, field, None) == value for scope in (previous, prior)
        ):
            continue
        # Accept literal catalogue names, or a quoted synonym in the user's language.
        phrase = (getattr(decision, field + "_mention") or str(value).replace("_", " ")).strip()
        if not phrase or not re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", text, re.I):
            missing.append(field)
    return missing


def report_fields(result: ReportResult) -> dict[str, str]:
    """Compute a short takeaway without assuming that the first row ranks highest."""
    if not result.rows:
        return {}

    def formatted(value: int) -> str:
        if result.unit == "count":
            return f"{value:,}"
        return f"₹{Decimal(value) / 100:,.2f}".removesuffix(".00")

    fields = {"total": formatted(result.total)}
    top = max(result.rows, key=lambda row: row.value)
    if (len(result.rows) > 1 and top.value > 0
            and sum(row.value == top.value for row in result.rows) == 1):
        label = top.label.replace("_", " ")
        fields["top_group"] = label[:1].upper() + label[1:]
        fields["top_value"] = formatted(top.value)
        if all(row.value >= 0 for row in result.rows) and result.total > 0:
            share = Decimal(top.value) * 100 / result.total
            fields["top_value"] += f" ({format(share, '.1f').removesuffix('.0')}%)"
    return fields


def render_report(template: str, fields: dict[str, str]) -> str:
    for name in fields:
        token = "{" + name + "}"
        template = template.replace("{" + token + "}", token)
    tokens = re.compile(r"\{([a-z_]+)\}")
    if sorted(tokens.findall(template)) != sorted(fields):
        raise ValueError("Missing, repeated or unsupported report fact")
    remaining = tokens.sub("", template)
    if (not any(char.isalpha() for char in remaining) or "{" in remaining or "}" in remaining
            or any(char.isdigit() for char in remaining)):
        raise ValueError("Ungrounded report narration")
    return template.format_map(fields)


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
    if language == "en-IN" or script_style == "romanized":
        if any(0x0900 <= ord(char) <= 0x0D7F and unicode_category(char).startswith("L") for char in template):
            raise ValueError("Narration did not use Latin script")
    elif language in blocks:
        lower, upper = blocks[language]
        if not any(lower <= ord(char) <= upper and unicode_category(char).startswith("L")
                   for char in template):
            raise ValueError("Narration did not use the requested native script")


class InvalidAccountSelection(ValueError):
    """The selected accounts cannot be used together."""


class ConversationService:
    def __init__(self, gateway: SarvamGateway, registry: ToolRegistry, session_factory):
        self.gateway = gateway
        self.registry = registry
        self.session_factory = session_factory
        # Only grouped snapshots, never questions, audio or narration.
        self._views = OrderedDict()

    async def _structured(self, messages, model, validate, *, stage, task=None, recover=None):
        schema = model.model_json_schema()
        for attempt in range(2):
            output = parsed = None
            try:
                output = await self.gateway.complete_json(messages, schema, task=task or stage)
                parsed = model.model_validate(output)
                return validate(parsed)
            except ValueError as error:
                if isinstance(error, ValidationError):
                    issues = [{"location": list(item["loc"]), "type": item["type"]}
                              for item in error.errors(include_input=False, include_context=False)]
                else:
                    issues = [{"type": type(error).__name__, "reason": str(error)}]
                logger.warning("%s rejected (attempt %s/2): %s", model.__name__, attempt + 1, issues)
                if attempt == 1:
                    if recover is not None and parsed is not None:
                        return recover(parsed)
                    raise StructuredResponseError(f"Invalid {model.__name__} response") from error
                messages = list(messages)
                if output is not None:
                    messages.append({"role": "assistant", "content": json.dumps(output, ensure_ascii=False)})
                messages.append({"role": "system", "content": interpretation_repair_prompt(stage, issues)})

    async def _reply_result(self, request, context):
        messages = [{"role": "system", "content": interpreter_prompt(context)},
                    *[m.model_dump() for m in request.history],
                    {"role": "user", "content": request.text}]

        def validate(reply):
            validate_narration_language(reply.answer, context["language"], context["script_style"])
            return reply

        # Monthly results share the reply schema but require financial narration.
        task = "narration" if "execution" in context else "interpreter"
        return await self._structured(messages, InterpreterReply, validate, stage="interpreter", task=task)

    async def answer(self, user_id: UUID, request: ConversationRequest) -> ConversationResponse:
        key = (user_id, request.account_ids, request.previous_result_id)
        previous_view = self._views.get(key)
        response = await self._answer(user_id, request, previous_view)
        if not response.follow_ups:
            response.follow_ups = follow_ups(response)
        if response.presentation and (response.report or response.monthly):
            self._views[(user_id, request.account_ids, response.id)] = response.model_copy(update={"answer": ""})
            if len(self._views) > 64:
                self._views.popitem(last=False)
        return response

    async def _render(self, user_id, result, execution, display, params):
        context = ViewContext(user_id, execution.context.reference_date, result=result, execution=execution)
        rendered = await self.registry.execute("render_visualization",
            {"type": display, "params": params}, context)
        logger.info("render_visualization requested=%s final=%s fallback=%s",
                    display, rendered.display, rendered.fallback)
        return rendered

    async def _answer(self, user_id, request, previous_view):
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
                    raise InvalidAccountSelection("Selected accounts must use INR")

        key, locale = suggested_question(request.text)
        # A stale or mismatched key must never override typed text.
        if request.follow_up_key != key:
            request = request.model_copy(update={"follow_up_key": None})
        preset = {
            "channels": dict(action="financial_report", dimension="payment_channel"),
            "category": dict(action="financial_report", dimension="category"),
            "monthly": dict(action="financial_report", dimension="month", ordering="group_asc"),
            "highest": dict(action="spending_breakdown", operation="highest_month", display="table"),
            "total": dict(action="spending_summary"),
        }.get(request.follow_up_key)

        def extract(turn):
            if (not turn.language and request.language_mode == "auto"
                    and turn.requires_date_clarification and any(c.isalpha() for c in request.text)):
                raise ValueError("Identify the language of this written date correction")
            if key and key not in ("last_month", "this_month"):
                # These complete catalogue questions contain no time constraint.
                turn = turn.model_copy(update={"date_mention": None, "requires_date_clarification": False})
                return turn, turn.response_locale(request), None
            return turn, turn.response_locale(request), turn.date_query(request.text)

        def unresolved_date(turn):
            # A valid extraction with an ungrounded date is conversational uncertainty.
            # Never execute the invented range or silently expand it to all history.
            if turn.explicit_language and not turn.language:
                raise StructuredResponseError("Explicit language missing")
            turn = turn.model_copy(update={"requires_date_clarification": True, "date_mention": None})
            return turn, turn.response_locale(request), None

        if preset:
            turn = TurnExtraction(language="hi-IN" if locale == "hinglish" else locale,
                script_style="romanized" if locale == "hinglish" else "native",
                explicit_language=False, date_mention=None, requires_date_clarification=False)
            response_language, script_style = turn.response_locale(request)
            requested_dates = None
        else:
            turn, (response_language, script_style), requested_dates = await self._structured([
                {"role": "system", "content": extraction_prompt(request.reference_date)},
                {"role": "user", "content": request.text},
            ], TurnExtraction, extract, stage="extraction", recover=unresolved_date)
        reply_context = {"language": response_language, "script_style": script_style}
        context = {
            **reply_context,
            "reference_date": request.reference_date.isoformat(),
            "date_mention": turn.date_mention,
            "financial_catalogue": query_catalogue(),
            "follow_up_key": request.follow_up_key,
            "requires_date_clarification": turn.requires_date_clarification,
            "previous_view": (previous_view.report.spec.model_dump(mode="json") if previous_view.report
                              else {"dimension": "month"}) if previous_view else None,
            "previous_filters": request.previous_scope.model_dump(mode="json", exclude={"operation"}) if request.previous_scope else None,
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
        prior = previous_view.report.spec if previous_view and previous_view.report else None

        def interpret(result):
            decision = result.plan
            if turn.requires_date_clarification and decision.action != "clarify":
                raise ValueError("Ask which date or period the user means")
            if requested_dates and decision.action == "change_visualization":
                raise ValueError("A new period requires a fresh lookup")
            if decision.action in ("financial_report", "spending_summary", "spending_breakdown"):
                # Retain the established monthly ranking and evidence contracts. Other
                # metrics and filters need the general report, never a spending-only tool.
                if not preset and (decision.action == "financial_report" or decision.dimension
                                   or decision.account_kind or decision.payment_channel):
                    missing = unsupported_filters(decision, request.text, request.previous_scope, prior)
                    if missing:
                        raise ValueError(f"Unrequested filters: {', '.join(missing)}. Remove them or clarify.")
                if prior and request.follow_up_key and request.follow_up_key != "highest":
                    decision.payment_channel = decision.payment_channel or prior.payment_channel
                    decision.account_kind = decision.account_kind or prior.account_kind
                    if request.follow_up_key in ("last_month", "this_month"):
                        decision.action = "financial_report"
                        decision.measure, decision.dimension = prior.measure, prior.dimension
                        decision.ordering, decision.category = prior.ordering, prior.category
                        decision.operation = None
                if decision.action == "spending_breakdown" and decision.operation == "monthly_totals":
                    if decision.dimension not in (None, "total", "month"):
                        raise ValueError("Clarify which grouping to use")
                    # Legacy monthly plans use the same report as any other series.
                    decision.action = "financial_report"
                    decision.dimension = "month"
                    decision.operation = None
                if (decision.measure not in (None, "net_spending") or decision.account_kind
                        or decision.payment_channel or decision.dimension and decision.action == "spending_summary"):
                    if decision.operation in ("highest_month", "list_months"):
                        raise ValueError("Use a grouped financial report for this measure")
                    if decision.action == "spending_breakdown" and not decision.dimension:
                        decision.dimension = "month"
                    decision.action = "financial_report"
                if decision.action == "financial_report":
                    decision.dimension = decision.dimension or "total"
                    if decision.dimension in get_args(Granularity) and not decision.ordering:
                        decision.ordering = "group_asc"
            dates = requested_dates
            previous = request.previous_scope
            if request.follow_up_key and previous and decision.action in (
                "financial_report", "spending_summary", "spending_breakdown"
            ):
                decision.reuse_scope = True
                if decision.category is None and METRICS[decision.measure or "net_spending"].kinds == ("expense",):
                    decision.category = previous.category
            if dates is None and decision.reuse_scope and previous and previous.start_date:
                dates = DateQuery(period=DatePeriod.CUSTOM, start_date=previous.start_date, end_date=previous.end_date)
            dates = dates or DateQuery(period=DatePeriod.THIS_YEAR)
            action = decision.to_action(dates)
            if action.action == "clarify":
                validate_narration_language(action.clarification_question, response_language, script_style)
            return decision, action, dates

        def clarify_date(_):
            decision = PlanningDecision(action="clarify",
                clarification_question=date_clarification(response_language, script_style))
            return decision, decision.to_action(), None

        def recover_plan(result):
            if turn.requires_date_clarification:
                return clarify_date(result)
            if unsupported_filters(result.plan, request.text, request.previous_scope, prior):
                decision = PlanningDecision(action="clarify",
                    clarification_question=report_clarification(response_language, script_style))
                return decision, decision.to_action(), None
            raise StructuredResponseError("Invalid ConversationPlan response")

        if preset:
            decision, plan, dates = interpret(ConversationPlan(plan=PlanningDecision(**preset)))
        elif turn.requires_date_clarification and not turn.date_mention:
            decision, plan, dates = clarify_date(None)
        else:
            decision, plan, dates = await self._structured(messages, ConversationPlan, interpret, stage="planning",
                recover=recover_plan)
        command = display_command(request.text)
        if not turn.requires_date_clarification and not turn.date_mention and command and (previous_view or request.previous_result_id):
            plan = ChangeVisualization(action="change_visualization", display=command)
        logger.info("planner action=%s display=%s routed=%s command=%s",
                    decision.action, decision.display, plan.action, command)
        # For a standalone ranking follow-up, the prior filters and requested operation
        # are both explicit. Avoid replaying the preceding discovery operation.
        if not turn.requires_date_clarification and not turn.date_mention and request.previous_scope and re.fullmatch(
            r"which (?:one |month |of (?:those|these)(?: months)? )?"
            r"(?:was|is|had) (?:the )?(?:highest|most)(?: spending)?[?!.]*",
            request.text.strip(), flags=re.IGNORECASE,
        ):
            decision, plan, dates = interpret(ConversationPlan(plan=PlanningDecision(
                action="spending_breakdown", operation="highest_month", reuse_scope=True, display="table",
            )))
        if plan.action == "change_visualization":
            if previous_view is None:
                return ConversationResponse(id=uuid4(), status="clarification", **reply_context,
                    reference_date=request.reference_date,
                    answer=view_message("missing", response_language, script_style))
            rendered = await self._render(user_id, previous_view.report or previous_view.monthly,
                previous_view.execution, plan.display, decision.params)
            components, display = rendered.components, rendered.display
            reason = rendered.fallback or "changed"
            changed = previous_view.model_copy(deep=True, update={
                "id": uuid4(), **reply_context, "components": components,
                "presentation": previous_view.presentation.model_copy(update={"type": display}),
                "answer": view_message(reason, response_language, script_style),
                "narration_status": "generated",
            })
            changed.follow_ups = follow_ups(changed)
            if changed.verification:
                changed.verification.steps = [step for step in changed.verification.steps if step.key != "view"]
                changed.verification.steps.insert(0, VerificationStep(
                    key="view", label="Changed display", detail="Reused previous figures without a new lookup"))
            return changed
        if plan.action == "respond":
            reply = await self._reply_result(request, {**reply_context, "intent": plan.kind,
                                                 "available_tools": context["available_tools"]})
            response = ConversationResponse(id=uuid4(), status="unsupported" if plan.kind == "unsupported" else "answered", answer=reply.answer,
                reference_date=request.reference_date, **reply_context)
            response.follow_ups = follow_ups(response, reply.follow_up_keys)
            return response
        if plan.action == "clarify":
            return ConversationResponse(id=uuid4(), status="clarification",
                answer=plan.clarification_question, reference_date=request.reference_date,
                **reply_context)
        tool_context = ToolContext(user_id, reference_date=request.reference_date)
        resolved = await self.registry.execute(
            "resolve_date_range",
            dates.model_dump(mode="json"),
            tool_context,
        )
        start, end = resolved.start_date, resolved.end_date
        async with self.session_factory() as session:
            span = await FinancialRepository(session).ledger_span(user_id, request.account_ids)
        source = "explicit" if requested_dates else "inherited" if dates.period == DatePeriod.CUSTOM else "default"
        suggested_keys = []

        def financial_answer(**fields):
            response = ConversationResponse(**fields)
            verify(response, span, source, request.account_ids)
            if response.confidence.level == "insufficient":
                response.status = "no_data"
            response.follow_ups = follow_ups(response, suggested_keys)
            return response

        if plan.action == "financial_report":
            previous = request.previous_scope if plan.reuse_scope else None
            args = plan.model_dump(exclude={"action", "display", "reuse_scope"})
            if previous and plan.category is None and METRICS[plan.measure].kinds == ("expense",):
                args["category"] = previous.category
            result = await self.registry.execute("financial_report", {
                **args, "start_date":start, "end_date":end, "account_ids":request.account_ids}, tool_context)
            execution = spending_execution(result, request.reference_date, start=start, end=end)
            fields = report_fields(result)
            rendered = await self._render(user_id, result, execution, plan.display, decision.params)
            components, display = rendered.components, rendered.display
            status = "generated"
            try:
                # The narrator needs fact roles, never raw paise or amounts in prior turns.
                prompt = report_prompt({
                    **reply_context, "empty": not result.rows,
                    "dimension": plan.dimension, "measure": plan.measure,
                    "required_placeholders": ["{" + name + "}" for name in fields],
                    "components": [item.model_dump() for item in components],
                })
                reply = InterpreterReply.model_validate(await self.gateway.complete_json(
                    [{"role": "system", "content": prompt}, {"role": "user", "content": REPORT_REQUEST}],
                    InterpreterReply.model_json_schema(), task="narration"))
                validate_narration_language(reply.answer, response_language, script_style)
                answer = render_report(reply.answer, fields)
                components = translated_components(components, execution, reply.components)
                suggested_keys = reply.follow_up_keys
            except (ValueError, ApiError, httpx.HTTPError, TimeoutError) as error:
                logger.warning("Grouped report narration unavailable (%s)", type(error).__name__)
                template = report_fallback(response_language, script_style, plan.measure, plan.dimension, fields)
                answer, status = template.format_map(fields), "fallback"
            if rendered.fallback in ("shares", "single"):
                answer += " " + view_message(rendered.fallback, response_language, script_style)
            return financial_answer(id=uuid4(), status="answered", answer=answer, report=result, execution=execution, components=components,
                reference_date=request.reference_date, **reply_context, narration_status=status,
                scope=MonthlyScope(operation="monthly_totals", category=args["category"], start_date=start, end_date=end),
                presentation=Presentation(type=display, dataset="report", x_key="label",
                                          y_key="value", unit=result.unit) if display else None)
        if plan.action == "spending_breakdown":
            previous = request.previous_scope if plan.reuse_scope else None
            category = plan.category if plan.category is not None else (previous.category if previous else None)
            scope = MonthlyScope(operation=plan.operation, category=category, start_date=start, end_date=end)
            result = await self.registry.execute("spending_breakdown", {
                **scope.model_dump(mode="json"), "account_ids": request.account_ids}, tool_context)
            execution = spending_execution(result, request.reference_date, start=start, end=end)
            suggestions = []
            display = plan.display or ("line" if plan.operation == "monthly_totals" else "table")
            labels = [row.month.strftime("%B %Y") for row in result.rows]
            if plan.operation != "list_months":
                labels = [f"{label} (INR {Decimal(row.net_paise) / 100:,.2f})"
                          for label, row in zip(labels, result.rows)]
            facts = ", ".join(labels)
            status = "generated"
            try:
                reply = await self._reply_result(request, {**reply_context, "execution":execution.model_dump(mode="json"), "intent": plan.operation,
                                                       "empty": not result.rows})
                template = reply.answer
                suggestions = reply.components
                if result.rows and template.count("{result}") != 1:
                    raise ValueError("Missing computed monthly result")
                if any(char.isdigit() for char in template):
                    raise ValueError("Unexpected numerical claim")
                answer = template.replace("{result}", facts)
                suggested_keys = reply.follow_up_keys
            except (ValueError, ApiError, httpx.HTTPError, TimeoutError):
                answer = facts or "No matching recorded expenses."
                status = "fallback"
            rendered = await self._render(user_id, result, execution, display, decision.params)
            components = translated_components(rendered.components, execution, suggestions)
            if rendered.fallback in ("shares", "single"):
                answer += " " + view_message(rendered.fallback, response_language, script_style)
            return financial_answer(id=uuid4(), status="answered", answer=answer, scope=scope,
                monthly=result, execution=execution, components=components, reference_date=request.reference_date, **reply_context,
                narration_status=status, presentation=Presentation(type=components[0].type,
                    dataset="months", x_key="month", y_key="net_paise") if result.rows else None)
        tool_request = SpendingSummaryRequest(
            category=plan.category, start_date=resolved.start_date,
            end_date=resolved.end_date, account_ids=request.account_ids)
        summary = await self.registry.execute(
            "spending_summary", tool_request.model_dump(mode="json"), tool_context)
        execution = spending_execution(summary, request.reference_date)
        suggestions = []
        facts = {
            "execution": execution.model_dump(mode="json"),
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
                Narration.model_json_schema(), task="narration"))
            validate_narration_language(narration.template, response_language, script_style)
            answer = render_narration(narration.template, summary)
            suggestions = narration.components
            suggested_keys = narration.follow_up_keys
        except (ValueError, ApiError, httpx.HTTPError, TimeoutError, IndexError) as error:
            logger.warning("Spending narration unavailable (%s)", type(error).__name__)
            # Preserve verified results when explanation generation is unavailable.
            narration_status = "fallback"
            answer = render_narration(
                fallback_narration(response_language, script_style), summary)
        components = spending_components(summary, execution, None, suggestions)
        return financial_answer(
            id=uuid4(), status="answered", answer=answer, reference_date=request.reference_date, **reply_context,
            spending=summary, execution=execution, components=components, narration_status=narration_status,
            scope=MonthlyScope(operation="monthly_totals", category=plan.category,
                               start_date=resolved.start_date, end_date=resolved.end_date),
            presentation=Presentation(type="table", dataset="evidence", x_key="occurred_on",
                                      y_key="amount_paise") if summary.evidence else None)
