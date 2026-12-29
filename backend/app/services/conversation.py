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

from app.services.scenario_presentation import calculated_presentation
from app.services.financial_query import Granularity, METRICS, query_catalogue
from app.services.answer_details import follow_ups, suggested_question, verify, suggested_labels
from app.services.investigation import investigate
from app.services.upcoming import upcoming_obligations
from app.prompts import upcoming_prompt, analysis_prompt
from app.services.analysis import analyse
from app.schemas.investigation import InvestigationAction
from app.services.visualization import spending_components, spending_execution, translated_components
from app.tools.visualization import ViewContext, display_command
from app.prompts import view_message, date_clarification, report_clarification
from app.tools.report import ReportResult
from app.schemas.look_back import LookBackResult, SimulationArtifact, ScenarioPresentation
from app.schemas.visualization import ExecutionResult, ExecutionContext, Metric, Dataset, DailyPoint, ComponentSelection
from app.tools.breakdown import MonthlyScope
from app.schemas.conversation import ChangeVisualization, InterpreterReply, Presentation, PlanningDecision, InvestigationNarration, FollowUp, LookAheadDraft
from app.services.tag_search import explicit_tags, match_tags, tag_dimension
from app.services.insights import day, report_insights
from app.services.translation import from_english, to_english
from app.prompts import language_extraction_prompt, date_extraction_prompt, interpreter_prompt, look_back_prompt, look_back_fallback
from app.categories import SpendingCategory, SpendingGroup
from app.dates import DatePeriod, DateQuery
from app.providers.sarvam import SarvamGateway, StructuredResponseError
from app.prompts import (
    NARRATION_REQUEST, fallback_narration, narration_prompt, planning_prompt,
    interpretation_repair_prompt, report_fallback, report_prompt, REPORT_REQUEST,
    investigation_prompt, investigation_plan_prompt,
)
from app.repositories.financial import FinancialRepository
from app.schemas.conversation import (
    ConversationPlan, ConversationRequest, ConversationResponse, TurnExtraction, LanguageExtraction, DateExtraction,
    Narration, LookBackNarration, VerificationStep, Verification,
)
from app.schemas.spending import SpendingSummary, SpendingSummaryRequest
from app.tools.registry import ToolContext, ToolRegistry


logger = logging.getLogger(__name__)


def planner_messages(request, turn, reply_context, registry, previous_spec):
    context = {
        **reply_context,
        "mode": turn.mode,
        "reference_date": request.reference_date.isoformat(),
        "date_mention": turn.date_mention,
        "financial_catalogue": query_catalogue(),
        "follow_up_key": request.follow_up_key,
        "requires_date_clarification": turn.requires_date_clarification,
        "previous_view": previous_spec,
        "previous_filters": request.previous_scope.model_dump(mode="json", exclude={"operation"}) if request.previous_scope else None,
        "has_selected_accounts": bool(request.account_ids),
        "available_tools": registry.catalogue(),
        "categories": [category.value for category in SpendingCategory],
        "category_groups": [group.value for group in SpendingGroup],
    }
    return [
        {"role": "system", "content": planning_prompt(context)},
        *[message.model_dump() for message in request.history],
        {"role": "user", "content": request.text},
    ]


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
        phrase = (getattr(decision, field + "_mention", None) or str(value).replace("_", " ")).strip()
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


def render_investigation(template: str, fields: dict[str, str]) -> str:
    seen = []
    for literal, name, spec, conversion in Formatter().parse(template):
        if any(char.isdigit() for char in literal):
            raise ValueError("Investigation narration contains an unverified numerical claim")
        if name is not None:
            if name not in fields or spec or conversion:
                raise ValueError("Unsupported investigation fact placeholder")
            seen.append(name)
    if sorted(seen) != sorted(fields):
        raise ValueError("Investigation narration must include every completed task once")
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


def narration_attempts(language: str) -> int:
    """Translated templates get one corrective retry before the fallback text."""
    return 1 if language == "en-IN" else 2


class ScenarioConflict(ValueError):
    pass


class ScenarioUnavailable(ValueError):
    pass


class InvalidAccountSelection(ValueError):
    """The selected accounts cannot be used together."""


class ConversationService:
    def __init__(self, gateway: SarvamGateway, registry: ToolRegistry, session_factory, *, presentation_service=None):
        self.gateway = gateway
        self.registry = registry
        self.session_factory = session_factory
        self.presentation_service = presentation_service
        # Only grouped snapshots, never questions, audio or narration.
        self._views = OrderedDict()
        self._scenarios = OrderedDict()

    async def _structured(self, messages, model, validate, *, stage, task=None, recover=None, attempts=2):
        schema = model.model_json_schema()
        for attempt in range(attempts):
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
                logger.warning("%s rejected (attempt %s/%s): %s", model.__name__, attempt + 1, attempts, issues)
                if attempt == attempts - 1:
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
            # A free reply has no ledger behind it, so it must not recite results.
            if "execution" not in context and (
                    re.search(r"\b20\d\d-\d\d\b", reply.answer)
                    or len(re.findall(r"₹\s?\d", reply.answer)) > 2):
                raise ValueError("Do not list amounts or months from earlier answers")
            return reply

        # Monthly results share the reply schema but require financial narration.
        task = "narration" if "execution" in context else "interpreter"
        return await self._structured(messages, InterpreterReply, validate, stage="interpreter", task=task)

    def simulation_artifact(self, user_id: UUID, scenario_id: UUID) -> SimulationArtifact | None:
        artifact = self._scenarios.get((user_id, scenario_id))
        if artifact:
            return artifact.model_copy(deep=True)
        # Read earlier conversation snapshots only if they have not been replaced.
        for (owner, _, result_id), value in self._views.items():
            if owner == user_id and result_id == scenario_id and value.simulation:
                return value.simulation.model_copy(deep=True)
        return None

    def require_scenario(self, user_id, scenario_id, revision):
        artifact = self.simulation_artifact(user_id, scenario_id)
        if artifact is None:
            raise ScenarioUnavailable("This scenario has expired. Run a new comparison.")
        if artifact.revision != revision:
            raise ScenarioConflict("This scenario changed. Refresh its latest result and try again.")
        return artifact

    def store_scenario(self, user_id, result, reference_date, scenario_id=None, revision=None, new_id=None):
        current = self.require_scenario(user_id, scenario_id, revision) if scenario_id else None
        artifact = SimulationArtifact(
            id=scenario_id or new_id or uuid4(), user_id=user_id, reference_date=reference_date,
            revision=current.revision + 1 if current else 1, result=result,
            presentation=calculated_presentation(result, reference_date))
        self._scenarios[(user_id, artifact.id)] = artifact
        if len(self._scenarios) > 64:
            expired, _ = self._scenarios.popitem(last=False)
            for key, value in list(self._views.items()):
                if key[0] == expired[0] and value.simulation and value.simulation.id == expired[1]:
                    del self._views[key]
        return artifact.model_copy(deep=True)

    async def answer(self, user_id: UUID, request: ConversationRequest) -> ConversationResponse:
        key = (user_id, request.account_ids, request.previous_result_id)
        previous_view = self._views.get(key)
        active = None
        if request.scenario_id:
            active = self.require_scenario(user_id, request.scenario_id, request.scenario_revision)
            if request.account_ids and set(request.account_ids) != set(active.result.request.account_ids):
                raise InvalidAccountSelection("Scenario account selection does not match")
        elif previous_view and previous_view.simulation:
            old = previous_view.simulation
            active = self.simulation_artifact(user_id, old.id)
            if active is None:
                raise ScenarioUnavailable("This scenario has expired. Run a new comparison.")
        if active:
            # Scenario snapshots are authoritative. Never resolve assumptions from narration.
            previous_view = ConversationResponse(
                id=active.id, status="answered", answer="", reference_date=active.reference_date,
                language=request.language, simulation=active, look_back=active.result)
        response = await self._translated_answer(user_id, request, previous_view)
        if active:
            # Check again after provider and database awaits, including explanation-only turns.
            self.require_scenario(user_id, active.id, active.revision)
        if response.look_back:
            if previous_view and response.look_back == previous_view.look_back:
                response.simulation = active
            else:
                response.simulation = self.store_scenario(
                    user_id, response.look_back, request.reference_date,
                    active.id if active else None, active.revision if active else None, new_id=response.id)
        if response.simulation and response.execution:
            selected = ScenarioPresentation(execution=response.execution,
                components=tuple(c for c in response.components if c.dataset_ref != "comparison"),
                source=response.visualization_source)
            response.simulation = response.simulation.model_copy(update={"presentation": selected})
            self._scenarios[(user_id, response.simulation.id)] = response.simulation
        if not response.follow_ups and not response.look_back:
            response.follow_ups = follow_ups(response)
        if response.look_back or response.presentation and (response.report or response.monthly):
            self._views[(user_id, request.account_ids, response.id)] = response.model_copy(update={"answer": ""})
            if len(self._views) > 64:
                self._views.popitem(last=False)
        return response

    async def select_scenario_presentation(self, user_id, scenario_id, revision):
        current = self.require_scenario(user_id, scenario_id, revision)
        selected = (await self.presentation_service.select(current.result, current.reference_date)
                    if self.presentation_service else calculated_presentation(current.result, current.reference_date))
        self.require_scenario(user_id, scenario_id, revision)
        current = current.model_copy(update={"presentation": selected})
        self._scenarios[(user_id, scenario_id)] = current
        return current

    async def _look_back(self, user_id, request, plan, requested_dates, previous_view, locale):
        previous = previous_view.look_back.request if previous_view and previous_view.look_back else None
        category = plan.category or (previous.category if previous else None)
        percentage = plan.percentage or (previous.percentage if previous else None)
        merchant = plan.merchant if plan.merchant is not None else (previous.merchant if previous else None)
        if not category or percentage is None or plan.reuse_scope and previous is None:
            # A clarification is a successful conversation turn and must not execute the tool.
            reply = await self._reply_result(request, {**locale, "intent": "clarify_look_back",
                "missing": ["category" if not category else "", "percentage" if percentage is None else "",
                            "previous scenario" if plan.reuse_scope and previous is None else ""]})
            return ConversationResponse(id=uuid4(), status="clarification", answer=reply.answer,
                                        reference_date=request.reference_date, **locale)
        if requested_dates:
            dates = requested_dates
        elif previous:
            dates = DateQuery(period="custom", start_date=previous.start_date, end_date=previous.end_date)
        else:
            dates = DateQuery(period="last_n_months", count=6)
        resolved = await self.registry.execute("resolve_date_range", dates.model_dump(mode="json"),
                                              ToolContext(user_id, request.reference_date))
        async with self.session_factory() as session:
            accounts = await FinancialRepository(session).accounts(user_id, request.reference_date)
        ids = list(request.account_ids) if request.account_ids else (
            list(previous.account_ids) if previous else
            [a.id for a in accounts if a.currency_code == "INR" and a.kind in ("bank", "cash", "credit_card")])
        replay = previous.replay_account_id if previous else next(
            (a.id for a in accounts if a.id in ids and a.kind in ("bank", "cash")), None)
        try:
            result = await self.registry.execute("look_back", dict(
                category=category, percentage=percentage, start_date=resolved.start_date,
                end_date=resolved.end_date, account_ids=ids, replay_account_id=replay, merchant=merchant,
            ), ToolContext(user_id, request.reference_date))
        except ValueError as exc:
            reply = await self._reply_result(request, {**locale, "intent": "clarify_look_back",
                                                       "limitation": str(exc)})
            return ConversationResponse(id=uuid4(), status="clarification", answer=reply.answer,
                                        reference_date=request.reference_date, **locale)
        result = LookBackResult.model_validate(result)
        named = [a.name for a in accounts if a.id in ids]
        replay_name = next((a.name for a in accounts if a.id == replay), "None")
        result = result.model_copy(update={"notes": (*result.notes,
            "Spending accounts: " + ", ".join(named),
            "Daily balance account: " + replay_name,
            "Percentage: " + str(percentage) + "%; category: " + category,
        )})
        return await self._look_back_response(request, result, locale)

    async def _look_back_response(self, request, result, locale, focus=None):
        replay_name = next((note.split(": ", 1)[1] for note in result.notes
                            if note.startswith("Daily balance account: ")), "Selected account")
        presentation = (await self.presentation_service.select(result, request.reference_date)
                        if self.presentation_service else calculated_presentation(result, request.reference_date))
        execution = presentation.execution
        components = list(presentation.components)
        if result.replay:
            components.append(ComponentSelection(type="scenario_comparison", dataset_ref="comparison"))
        money = lambda n: "INR " + format(Decimal(n)/100, ",.2f")
        fields = dict(actual=money(result.actual_net_paise), hypothetical=money(result.hypothetical_net_paise),
                      reduction=money(result.reduction_paise))
        if result.replay:
            fields["cash_improvement"] = money(result.replay.ending_balance_difference_paise)
        if focus == "monthly":
            totals = {}
            for account in result.accounts:
                for change in account.changes:
                    month = change.occurred_on.strftime("%Y-%m")
                    totals[month] = totals.get(month, 0) + change.original_paise - change.hypothetical_paise
            if totals:
                best = max(totals.values())
                fields = {"reduction": money(result.reduction_paise),
                          "peak_month": ", ".join(k for k,v in sorted(totals.items()) if v == best),
                          "peak_month_reduction": money(best)}
        elif focus == "gaps" and result.replay:
            timeline = result.replay.scenario
            fields = {"gap_count": str(len(timeline.gaps)),
                      "deficit_days": str(sum(d.funding_required_paise > 0 for d in timeline.days)),
                      "peak_shortfall": money(max(d.funding_required_paise for d in timeline.days)),
                      "first_shortfall": timeline.gaps[0].start_date.isoformat() if timeline.gaps else "None",
                      "recovery": (timeline.gaps[0].recovery_date.isoformat()
                                   if timeline.gaps and timeline.gaps[0].recovery_date else
                                   "Unrecovered at period end" if timeline.gaps else "No recovery needed")}
        status = "generated"
        try:
            def check(narration):
                answer = render_report(narration.template, fields)
                validate_narration_language(narration.template, locale["language"], locale["script_style"])
                return answer

            answer = await self._structured([
                {"role": "system", "content": look_back_prompt({
                    **locale, "facts": list(fields), "assumptions": result.request.model_dump(mode="json",
                    exclude={"account_ids", "replay_account_id"}), "notes": result.notes, "cash_replay_available": bool(result.replay), "focus": focus,
                    "fact_descriptions": {name: name.replace("_", " ") for name in fields}})},
                {"role": "user", "content": request.text},
            ], LookBackNarration, check, stage="narration", task="narration",
                attempts=narration_attempts(locale["language"]))
        except (ValueError, ApiError, httpx.HTTPError, TimeoutError) as error:
            logger.warning("Look Back narration fallback (%s)", str(error))
            answer = look_back_fallback(locale["language"], locale["script_style"], fields, focus)
            status = "fallback"
        return ConversationResponse(id=uuid4(), status="answered", answer=answer,
            reference_date=request.reference_date, look_back=result, execution=execution,
            components=components, narration_status=status, visualization_source=presentation.source,
            verification=Verification(steps=[
                VerificationStep(key="scope", label="Historical scope",
                    detail=f"{result.request.start_date} to {result.request.end_date}", status="completed"),
                VerificationStep(key="changes", label="Changed purchases",
                    detail=str(sum(len(a.changes) for a in result.accounts)), status="completed"),
                VerificationStep(key="cash", label="Daily cash replay",
                    detail=replay_name, status="completed" if result.replay else "limited"),
            ], assumptions=list(result.notes)), **locale)

    async def _upcoming(self, user_id, request, plan, requested_dates, locale):
        try:
            outcome = await upcoming_obligations(
                user_id=user_id, reference=request.reference_date, account_ids=request.account_ids,
                horizon_days=plan.horizon_days, requested_dates=requested_dates,
                session_factory=self.session_factory)
        except ValueError as error:
            return ConversationResponse(id=uuid4(), status="clarification", answer=str(error),
                                        reference_date=request.reference_date, **locale)
        return await self._fact_response(request, outcome, locale, upcoming_prompt, outcome.has_items)

    async def _analysis(self, user_id, request, plan, requested_dates, locale):
        category = plan.category
        if category:
            phrase = (plan.category_mention or category.value.replace("_", " ")).strip()
            if not re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", request.text, re.I):
                category = None
        try:
            outcome = await analyse(
                plan.analysis_kind, user_id=user_id, reference=request.reference_date,
                account_ids=request.account_ids, requested_dates=requested_dates,
                compare_to=plan.compare_to or "previous_period", category=category,
                registry=self.registry, session_factory=self.session_factory)
        except ValueError as error:
            return ConversationResponse(id=uuid4(), status="clarification", answer=str(error),
                                        reference_date=request.reference_date, **locale)
        return await self._fact_response(request, outcome, locale, analysis_prompt, outcome.has_data)

    async def _fact_response(self, request, outcome, locale, prompt, has_data):
        """The model arranges computed sentences; it never writes a figure."""
        context = {**locale, "required_placeholders": ["{" + key + "}" for key in outcome.facts]}
        status = "generated"
        try:
            def check(narration):
                validate_narration_language(narration.template, locale["language"], locale["script_style"])
                return render_investigation(narration.template, outcome.facts)

            answer = await self._structured([
                {"role": "system", "content": prompt(context)},
                {"role": "user", "content": request.text},
            ], LookBackNarration, check, stage="narration", task="narration",
                attempts=narration_attempts(locale["language"]))
        except (ValueError, ApiError, httpx.HTTPError, TimeoutError) as error:
            logger.warning("Fact narration fallback (%s)", type(error).__name__)
            answer, status = ". ".join(outcome.facts.values()) + ".", "fallback"
        return ConversationResponse(
            id=uuid4(), status="answered" if has_data else "no_data", answer=answer,
            reference_date=request.reference_date, execution=outcome.execution,
            components=outcome.components, verification=outcome.verification,
            narration_status=status, **locale)

    async def _look_ahead_handoff(self, request, plan, locale):
        """Chat never runs a future simulation: the user confirms inputs in the form."""
        mention = plan.what_if_amount_mention
        if mention and mention.casefold() not in request.text.casefold():
            mention = None
        draft = LookAheadDraft(kind=plan.what_if_kind, question=request.text,
                               amount_mention=mention, delay_days=plan.delay_days)
        reply = await self._reply_result(request, {
            **locale, "intent": "look_ahead_handoff", "what_if_kind": plan.what_if_kind,
            "beyond_form_limit": bool(plan.horizon_days and plan.horizon_days > 60)})
        response = ConversationResponse(
            id=uuid4(), status="answered", answer=reply.answer, look_ahead_draft=draft,
            reference_date=request.reference_date, **locale)
        label = request.text.strip()[:180]
        response.follow_ups = [FollowUp(key="explore_runway", label=label, question=label)]
        return response

    async def _render(self, user_id, result, execution, display, params):
        context = ViewContext(user_id, execution.context.reference_date, result=result, execution=execution)
        rendered = await self.registry.execute("render_visualization",
            {"type": display, "params": params}, context)
        logger.info("render_visualization requested=%s final=%s fallback=%s",
                    display, rendered.display, rendered.fallback)
        return rendered

    async def _extract_language(self, request):
        def validate_language(language):
            if language.explicit_language and not language.language:
                raise ValueError("Explicit language is missing")
            if request.language_mode == "auto" and language.language is None and any(
                character.isalpha() for character in request.text
            ):
                raise ValueError("Identify the language of this written message")
            return language

        return await self._structured([
            {"role": "system", "content": language_extraction_prompt()},
            {"role": "user", "content": request.text},
        ], LanguageExtraction, validate_language, stage="language_extraction", task="language_extraction")

    async def _translated_answer(self, user_id, request, previous_view):
        """Run the pipeline in English and translate only the question and the answer."""
        if not hasattr(self.gateway, "translate"):
            return await self._answer(user_id, request, previous_view)
        english_turn = LanguageExtraction(language="en-IN", script_style="native", explicit_language=False)
        key, locale = suggested_question(request.text)
        if key and key == request.follow_up_key:
            # Catalogue questions already have an exact English wording.
            if locale == "en-IN":
                return await self._answer(user_id, request, previous_view)
            target = "hi-IN" if locale == "hinglish" else locale
            style = "romanized" if locale == "hinglish" else "native"
            text = suggested_labels("en-IN")[key]
            language = None
        else:
            language = await self._extract_language(request)
            if language.explicit_language:
                target, style = language.language, language.script_style
            elif request.language_mode == "selected" or language.language is None:
                target, style = request.language, request.script_style
            else:
                target, style = language.language, language.script_style
            source = language.language or "en-IN"
            if source == "en-IN" and target == "en-IN":
                return await self._answer(user_id, request, previous_view, language)
            text = request.text if source == "en-IN" else await to_english(self.gateway, request.text, source)
            if text is None:
                # Translation is unavailable: keep the native-language route.
                return await self._answer(user_id, request, previous_view, language)
            if source != "en-IN" and "@" in request.text:
                selected = explicit_tags(request.text, await self._user_tags(user_id))
                if selected:
                    # Mayura may translate a user's tag name. Keep the exact
                    # server-validated mentions for the scoped tag query.
                    text += " " + " ".join("@" + tag.name for tag in selected)

        english = request.model_copy(update={
            "text": text, "language": "en-IN", "script_style": "native"})
        response = await self._answer(user_id, english, previous_view, english_turn)
        if target == "en-IN":
            return response
        answer = await from_english(self.gateway, response.answer, target, style)
        if answer is None:
            # The verified English answer remains useful when Mayura cannot
            # preserve its text or figures in the requested language.
            return response

        update = {"answer": answer, "language": target, "script_style": style}
        if response.look_ahead_draft:
            update["look_ahead_draft"] = response.look_ahead_draft.model_copy(
                update={"question": request.text})
        response = response.model_copy(update=update)
        labels = suggested_labels("hinglish" if (target, style) == ("hi-IN", "romanized") else target)
        chips = []
        for chip in response.follow_ups:
            label = labels.get(chip.key) or await from_english(self.gateway, chip.label, target, style)
            chips.append(chip.model_copy(update={"label": label, "question": label}) if label else chip)
        response.follow_ups = chips
        highlights = []
        for line in response.highlights:
            highlights.append(await from_english(self.gateway, line, target, style) or line)
        response.highlights = highlights
        components = []
        for item in response.components:
            label = item.label and await from_english(self.gateway, item.label, target, style)
            components.append(item.model_copy(update={"label": label}) if label else item)
        response.components = type(response.components)(components)
        return response

    async def _user_tags(self, user_id):
        async with self.session_factory() as session:
            return await FinancialRepository(session).user_tags(user_id)

    async def _tag_report(self, user_id, request, tags, requested_dates, reply_context):
        context = ToolContext(user_id, reference_date=request.reference_date)
        dates = requested_dates or DateQuery(period=DatePeriod.THIS_YEAR)
        resolved = await self.registry.execute("resolve_date_range", dates.model_dump(mode="json"), context)
        start, end = resolved.start_date, resolved.end_date
        async with self.session_factory() as session:
            span = await FinancialRepository(session).ledger_span(user_id, request.account_ids)

        async def query(chosen, dimension):
            return await self.registry.execute("financial_report", {
                "measure": "net_spending", "dimension": dimension,
                "ordering": "group_asc" if dimension == "month" else "value_desc",
                "start_date": start, "end_date": end, "account_ids": request.account_ids,
                "tag_ids": tuple(tag.id for tag in chosen)}, context)

        dimension = tag_dimension(request.text)
        names = tuple(tag.name for tag in tags)
        subject = " and ".join(names)
        result = await query(tags, dimension)
        execution = spending_execution(result, request.reference_date, start=start, end=end)
        answer, highlights = report_insights(result, measure="net_spending", dimension=dimension,
                                             category=f"'{subject}' tagged", start=start, end=end)
        if len(tags) > 1:
            totals = [f"{tag.name}: ₹{Decimal((await query([tag], 'total')).total) / 100:,.2f}"
                      for tag in tags[:3]]
            highlights = [*totals, *highlights][:3]
        rendered = await self._render(user_id, result, execution, None, {})
        components = type(rendered.components)(
            item.model_copy(update={"label": f"{subject} by {dimension.replace('_', ' ')}"})
            if item.label else item for item in rendered.components)
        response = ConversationResponse(
            id=uuid4(), status="answered", answer=answer, highlights=highlights, report=result,
            execution=execution, components=components, reference_date=request.reference_date,
            **reply_context,
            scope=MonthlyScope(operation="financial_report", measure="net_spending", dimension=dimension,
                               ordering=result.spec.ordering, start_date=start, end_date=end, tags=names),
            presentation=Presentation(type=rendered.display, dataset="report", x_key="label",
                                      y_key="value", unit=result.unit) if rendered.display else None)
        verify(response, span, "explicit" if requested_dates else "default", request.account_ids)
        if response.confidence.level == "insufficient":
            response.status = "no_data"
        return response

    async def _answer(self, user_id, request, previous_view, language=None):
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
            if turn.language is None and request.language_mode == "auto":
                # Do not use a non-English preferred language as a guess for an English
                # first turn when the extractor omits its language field.
                if any("A" <= char <= "Z" or "a" <= char <= "z" for char in request.text):
                    turn = turn.model_copy(update={"language": "en-IN", "script_style": "native"})
            return turn, turn.response_locale(request), turn.date_query(request.text)

        if preset:
            turn = TurnExtraction(language="hi-IN" if locale == "hinglish" else locale,
                script_style="romanized" if locale == "hinglish" else "native",
                explicit_language=False, date_mention=None, requires_date_clarification=False)
            response_language, script_style = turn.response_locale(request)
            requested_dates = None
        else:
            language = language or await self._extract_language(request)

            def merged_turn(date_part):
                return TurnExtraction.model_validate({**language.model_dump(), **date_part.model_dump()})

            def unresolved_date(date_part):
                # An ungrounded date cannot silently widen the financial query.
                turn = merged_turn(date_part).model_copy(update={"requires_date_clarification": True, "date_mention": None})
                return turn, turn.response_locale(request), None

            turn, (response_language, script_style), requested_dates = await self._structured([
                {"role": "system", "content": date_extraction_prompt(request.reference_date)},
                {"role": "user", "content": request.text},
            ], DateExtraction, lambda date_part: extract(merged_turn(date_part)),
                stage="date_extraction", task="date_extraction", recover=unresolved_date)
        reply_context = {"language": response_language, "script_style": script_style}
        previous_tags = request.previous_scope.tags if request.previous_scope else ()
        tags = []
        if not key and not turn.requires_date_clarification:
            tags = match_tags(request.text, await self._user_tags(user_id), previous_tags)
        if tags:
            return await self._tag_report(user_id, request, tags, requested_dates, reply_context)
        previous_spec = (previous_view.report.spec.model_dump(mode="json") if previous_view.report
                         else {"dimension": "month"}) if previous_view else None
        messages = planner_messages(request, turn, reply_context, self.registry, previous_spec)
        if previous_view and previous_view.look_back:
            # Pass server-owned assumptions into the planner, never take scenario state from prose.
            ctx = json.loads(messages[0]["content"].split("## Application context\n")[1])
            ctx["previous_look_back"] = previous_view.look_back.request.model_dump(mode="json", exclude={"account_ids", "replay_account_id"})
            messages[0]["content"] = planning_prompt(ctx)
        prior = previous_view.report.spec if previous_view and previous_view.report else None

        def interpret(result):
            decision = result.plan
            if decision.action == "investigate" and not result.objectives:
                raise ValueError("List the questions this investigation should answer")
            if decision.action == "look_back":
                prior_look = previous_view.look_back.request if previous_view and previous_view.look_back else None
                category = decision.category or (prior_look.category if prior_look else None)
                percentage = decision.percentage or (prior_look.percentage if prior_look else None)
                if not category or percentage is None:
                    raise ValueError("Use clarify to ask for the missing Look Back category or percentage")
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
                # A terse new-period follow-up changes only its explicit dates. The prior
                # report's measure/grouping/filters are server-owned scope, not model guesses.
                previous_scope = request.previous_scope
                if (previous_scope and previous_scope.operation in ("financial_report", "monthly_totals")
                        and requested_dates and decision.action in ("financial_report", "spending_summary", "spending_breakdown")
                        and decision.measure in (None, "net_spending")
                        and decision.dimension in (None, "total")
                        and decision.category is None and decision.payment_channel is None
                        and decision.account_kind is None
                        and (decision.action != "spending_breakdown" or decision.operation == "monthly_totals")):
                    if previous_scope.operation == "monthly_totals":
                        # Spending-summary results use this legacy scope and should stay
                        # on the simple summary tool; carry its category and new dates.
                        decision.action = "spending_summary"
                        decision.category = previous_scope.category
                    else:
                        decision.action = "financial_report"
                        decision.measure = previous_scope.measure or "net_spending"
                        decision.dimension = previous_scope.dimension or "total"
                        decision.ordering = previous_scope.ordering or "value_desc"
                        decision.category = previous_scope.category
                        decision.payment_channel = previous_scope.payment_channel
                        decision.account_kind = previous_scope.account_kind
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
            if action.action == "investigate":
                action = action.model_copy(update={"objectives": result.objectives})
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
        if plan.action == "explain_scenario":
            if not previous_view or not previous_view.look_back:
                reply = await self._reply_result(request, {**reply_context, "intent": "clarify",
                    "missing": "Choose a scenario to explain."})
                return ConversationResponse(id=uuid4(), status="clarification", answer=reply.answer,
                    reference_date=request.reference_date, **reply_context)
            return await self._look_back_response(request, previous_view.look_back, reply_context, decision.scenario_focus)
        if plan.action == "look_back":
            return await self._look_back(user_id, request, plan, requested_dates, previous_view, reply_context)
        if plan.action == "investigate":
            def validate_tasks(action):
                for task in action.tasks:
                    if task.kind != "report":
                        continue
                    for field in ("category", "account_kind", "payment_channel"):
                        value = getattr(task.report, field)
                        if value is None:
                            continue
                        phrase = (getattr(task, field + "_mention") or str(value).replace("_", " ")).strip()
                        if not phrase or not re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", request.text, re.I):
                            raise ValueError(f"Unrequested investigation filter: {field}")
                return action

            try:
                plan = await self._structured([
                    {"role": "system", "content": investigation_plan_prompt({
                        "objectives": plan.objectives,
                        "reference_date": request.reference_date.isoformat(),
                        "language": response_language, "script_style": script_style,
                        "date_mention": turn.date_mention,
                        "requested_dates": requested_dates.model_dump(mode="json") if requested_dates else None,
                        "previous_scope": request.previous_scope.model_dump(mode="json") if request.previous_scope else None,
                        "financial_catalogue": query_catalogue(),
                    })},
                    *[item.model_dump() for item in request.history],
                    {"role": "user", "content": request.text},
                ], InvestigationAction, validate_tasks, stage="investigation_planning", task="planning")
            except StructuredResponseError:
                return ConversationResponse(
                    id=uuid4(),
                    status="unsupported",
                    answer=(
                        "I couldn't put together a verified step-by-step plan for that request right now. "
                        "You can ask about your recorded spending, monthly totals, or a historical Look Back scenario "
                        "— or try rephrasing your question with a clear period."
                    ),
                    reference_date=request.reference_date,
                    **reply_context,
                )
            try:
                outcome = await investigate(plan, user_id=user_id, reference=request.reference_date,
                    account_ids=request.account_ids, requested_dates=requested_dates,
                    registry=self.registry, session_factory=self.session_factory)
            except ValueError as error:
                return ConversationResponse(id=uuid4(), status="clarification",
                    answer=str(error), reference_date=request.reference_date, **reply_context)
            context = {**reply_context, "questions": [task.question for task in plan.tasks],
                       "required_placeholders": ["{" + key + "}" for key in outcome.facts],
                       "facts": {key: {"placeholder": "{" + key + "}", "verified_text": value}
                                 for key, value in outcome.facts.items()},
                       "runway_available": any(metric.unit == "months" for metric in outcome.execution.metrics.values())}

            def validate_combined(reply):
                validate_narration_language(reply.template, response_language, script_style)
                answer = render_investigation(reply.template, outcome.facts)
                if reply.explore_question:
                    validate_narration_language(reply.explore_question, response_language, script_style)
                return answer, reply.explore_question

            status = "generated"
            try:
                answer, explore_question = await self._structured([
                    {"role": "system", "content": investigation_prompt(context)},
                    {"role": "user", "content": request.text},
                ], InvestigationNarration, validate_combined, stage="investigation", task="narration")
            except (ValueError, ApiError, httpx.HTTPError, TimeoutError):
                answer = ". ".join(outcome.facts.values()) + "."
                explore_question = None
                status = "fallback"
            response = ConversationResponse(id=uuid4(), status="answered", answer=answer,
                reference_date=request.reference_date, **reply_context, execution=outcome.execution,
                components=outcome.components, verification=outcome.verification,
                narration_status=status)
            if explore_question and context["runway_available"]:
                response.follow_ups = [FollowUp(key="explore_runway", label=explore_question,
                                               question=explore_question)]
            return response
        if plan.action == "upcoming_obligations":
            return await self._upcoming(user_id, request, plan, requested_dates, reply_context)
        if plan.action == "financial_analysis":
            return await self._analysis(user_id, request, plan, requested_dates, reply_context)
        if plan.action == "look_ahead":
            return await self._look_ahead_handoff(request, plan, reply_context)
        if plan.action == "change_visualization":
            if previous_view and previous_view.look_back:
                return previous_view.model_copy(update={"id": uuid4(), "answer": view_message("changed", response_language, script_style)})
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
            previous = request.previous_scope
            try:
                reply = await self._reply_result(request, {**reply_context, "intent": plan.kind,
                    "previous_scope": previous.model_dump(mode="json") if previous else None,
                    "available_tools": self.registry.catalogue()})
                text, keys = reply.answer.strip("` \n"), reply.follow_up_keys
            except ValueError:
                if previous is None:
                    raise
                subject = previous.category.replace("_", " ") if previous.category else "all categories"
                if previous.tags:
                    subject = "the tags " + ", ".join(previous.tags)
                period = (f", from {day(previous.start_date)} to {day(previous.end_date)}"
                          if previous.start_date and previous.end_date else "")
                text, keys = f"The previous result covered {subject}{period}.", []
            response = ConversationResponse(id=uuid4(), status="unsupported" if plan.kind == "unsupported" else "answered", answer=text,
                reference_date=request.reference_date, **reply_context)
            response.follow_ups = follow_ups(response, keys)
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
            status, highlights = "generated", []
            if response_language == "en-IN" and script_style == "native":
                # Translated turns arrive here in English too.
                answer, highlights = report_insights(
                    result, measure=plan.measure, dimension=plan.dimension,
                    category=args["category"], start=start, end=end)
                if args["category"] is not None:
                    subject = args["category"].replace("_", " ").capitalize()
                    components = type(components)(
                        item.model_copy(update={"label": f"{subject} by {plan.dimension.replace('_', ' ')}"})
                        if item.label else item for item in components)
            else:
                try:
                    # The narrator needs fact roles, never raw paise or amounts in prior turns.
                    prompt = report_prompt({
                        **reply_context, "empty": not result.rows,
                        "dimension": plan.dimension, "measure": plan.measure,
                        "required_placeholders": ["{" + name + "}" for name in fields],
                        "components": [item.model_dump() for item in components],
                    })
                    def check(reply):
                        validate_narration_language(reply.answer, response_language, script_style)
                        return reply, render_report(reply.answer, fields)

                    reply, answer = await self._structured(
                        [{"role": "system", "content": prompt}, {"role": "user", "content": REPORT_REQUEST}],
                        InterpreterReply, check, stage="narration", task="narration",
                    attempts=narration_attempts(response_language))
                    components = translated_components(components, execution, reply.components)
                    suggested_keys = reply.follow_up_keys
                except (ValueError, ApiError, httpx.HTTPError, TimeoutError) as error:
                    logger.warning("Grouped report narration unavailable (%s)", type(error).__name__)
                    template = report_fallback(response_language, script_style, plan.measure, plan.dimension, fields)
                    answer, status = template.format_map(fields), "fallback"
            if rendered.fallback in ("shares", "single"):
                answer += " " + view_message(rendered.fallback, response_language, script_style)
            return financial_answer(id=uuid4(), status="answered", answer=answer, highlights=highlights, report=result, execution=execution, components=components,
                reference_date=request.reference_date, **reply_context, narration_status=status,
                scope=MonthlyScope(operation="financial_report", category=args["category"],
                    measure=args["measure"], dimension=args["dimension"], ordering=args["ordering"],
                    payment_channel=args["payment_channel"], account_kind=args["account_kind"],
                    start_date=start, end_date=end),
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
            def check(narration):
                validate_narration_language(narration.template, response_language, script_style)
                return narration, render_narration(narration.template, summary)

            narration, answer = await self._structured(
                [{"role": "system", "content": narration_prompt(facts)},
                 {"role": "user", "content": NARRATION_REQUEST}],
                Narration, check, stage="narration", task="narration",
                attempts=narration_attempts(response_language))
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
