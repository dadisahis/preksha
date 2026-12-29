from app.schemas.look_back import LookBackResult, SimulationArtifact
from app.schemas.investigation import InvestigateIntent
"""Validated conversation contracts for the first spending-query path."""
from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, OnErrorOmit, RootModel, model_validator

from app.visualizations.registry import BreakdownView, ShareParams
from app.schemas.visualization import ExecutionResult, ComponentSelection
from app.tools.report import ReportResult
from app.services.financial_query import (
    AccountKind, Dimension, Measure, Ordering, PaymentChannel, ReportSpec,
)
from app.tools.breakdown import MonthlyScope, Breakdown
from app.categories import SpendingCategory, SpendingGroup
from app.dates import DatePeriod, DateQuery, YearReference, current_date_in_india
from app.schemas.spending import SpendingSummary

Language = Literal[
    "en-IN", "hi-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN",
    "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN",
]

AnalystMode = Literal[
    "conversation",
    "query",
    "analyse_past",
    "plan_future",
    "display",
    "out_of_scope",
]


WhatIfKind = Literal[
    "income_delay", "purchase", "purchase_postponement", "subscription_pause",
    "spending_reduction", "cash_buffer",
]


AnalysisKind = Literal["period_comparison", "savings_rate", "fixed_vs_variable"]
CompareTo = Literal["previous_period", "same_period_last_year"]


class HistoryMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)



FollowUpKey = Literal["category", "monthly", "channels", "highest", "total", "last_month", "this_month", "explore_runway"]


class ConversationRequest(BaseModel):
    follow_up_key: FollowUpKey | None = None
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=2000)
    reference_date: date = Field(default_factory=current_date_in_india)
    language: Language = "en-IN"
    language_mode: Literal["auto", "selected"] = "auto"
    script_style: Literal["native", "romanized"] = "native"
    account_ids: tuple[UUID, ...] | None = Field(default=None, min_length=1)
    previous_result_id: UUID | None = None
    scenario_id: UUID | None = None
    scenario_revision: int | None = Field(default=None, strict=True, ge=1)
    previous_scope: MonthlyScope | None = None
    history: tuple[HistoryMessage, ...] = Field(default=(), max_length=10)

    @model_validator(mode="after")
    def validate_request(self):
        if (self.scenario_id is None) != (self.scenario_revision is None):
            raise ValueError("Scenario ID and revision must be supplied together")
        if not self.text.strip():
            raise ValueError("A question is required")
        if self.account_ids and len(set(self.account_ids)) != len(self.account_ids):
            raise ValueError("Selected account IDs must be unique")
        return self


class SpendingAction(DateQuery):
    action: Literal["spending_summary"]
    category: SpendingCategory | SpendingGroup | None
    clarification_question: None


class CalendarMonthAction(SpendingAction):
    """Compatibility name for existing named-month callers."""
    period: Literal["calendar_month"]
    month: int = Field(ge=1, le=12, strict=True)


class ClarificationAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["clarify"]
    category: None
    period: None
    start_date: None
    end_date: None
    clarification_question: str = Field(min_length=1, max_length=1000)


class DirectReplyAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["respond"]
    kind: Literal["greeting", "capabilities", "financial_concept", "unsupported"]
    answer: str | None = None


class SpendingPlan(RootModel[SpendingAction | ClarificationAction | DirectReplyAction]):
    pass


class MonthlyPlan(BaseModel):
    action: Literal["spending_breakdown"]
    operation: Literal["list_months", "monthly_totals", "highest_month"]
    category: SpendingCategory | SpendingGroup | None
    display: BreakdownView | None
    reuse_scope: bool


class Presentation(BaseModel):
    type: BreakdownView
    dataset: Literal["months", "evidence", "report"]
    x_key: Literal["month", "occurred_on", "label"]
    y_key: Literal["net_paise", "amount_paise", "value"]
    unit: Literal["INR_paise", "count"] = "INR_paise"


class FollowUp(BaseModel):
    key: FollowUpKey
    label: str
    question: str


class Confidence(BaseModel):
    score: int = Field(ge=0, le=4)
    level: Literal["high", "moderate", "low", "insufficient"]
    reasons: list[str]


class VerificationStep(BaseModel):
    key: str
    label: str
    detail: str
    status: Literal["completed", "limited"] = "completed"


class Verification(BaseModel):
    steps: list[VerificationStep]
    assumptions: list[str]


class SuggestedQuestions(BaseModel):
    follow_up_keys: list[OnErrorOmit[FollowUpKey]] = Field(default_factory=list)


class InterpreterReply(SuggestedQuestions):
    components: list[OnErrorOmit[ComponentSelection]] = Field(default_factory=list, max_length=8)
    answer: str = Field(min_length=1, max_length=2000)


class ReportPlan(ReportSpec):
    action: Literal["financial_report"]
    display: BreakdownView | None = None
    reuse_scope: bool = False


class ChangeVisualization(BaseModel):
    action: Literal["change_visualization"]
    display: BreakdownView


class LanguageExtraction(BaseModel):
    """Sarvam owns reply-language and script interpretation."""
    model_config = ConfigDict(extra="forbid")
    language: Language | None
    script_style: Literal["native", "romanized"]
    explicit_language: bool


class DateExtraction(BaseModel):
    """GLM selects scope/intent mode and a calendar label; Python resolves dates."""
    model_config = ConfigDict(extra="forbid")
    mode: AnalystMode | None = None
    requires_date_clarification: bool
    date_mention: str | None = Field(min_length=1)
    period: DatePeriod | None = None
    start_date: date | None = None
    end_date: date | None = None
    month: int | None = Field(default=None, ge=1, le=12, strict=True)
    year: int | None = Field(default=None, ge=1, le=9999, strict=True)
    year_reference: YearReference | None = None
    quarter: int | None = Field(default=None, ge=1, le=4, strict=True)
    count: int | None = Field(default=None, ge=1, le=3660, strict=True)


class TurnExtraction(BaseModel):
    """Only the latest user text is used to extract language, mode and dates."""
    model_config = ConfigDict(extra="forbid")
    mode: AnalystMode | None = None
    language: Language | None
    script_style: Literal["native", "romanized"]
    explicit_language: bool
    requires_date_clarification: bool
    date_mention: str | None = Field(min_length=1, description="Exact date phrase from the latest question, or null when absent")
    period: DatePeriod | None = None
    start_date: date | None = None
    end_date: date | None = None
    month: int | None = Field(default=None, ge=1, le=12, strict=True)
    year: int | None = Field(default=None, ge=1, le=9999, strict=True)
    year_reference: YearReference | None = None
    quarter: int | None = Field(default=None, ge=1, le=4, strict=True)
    count: int | None = Field(default=None, ge=1, le=3660, strict=True)

    @model_validator(mode="before")
    @classmethod
    def ignore_frequency_as_period(cls, value):
        """Frequency labels describe buckets. They never identify an interval."""
        if not isinstance(value, dict):
            return value
        data = dict(value)
        # Ignore the retired extractor field when replaying earlier provider outputs.
        data.pop("granularity", None)
        frequencies = {"daily": "day", "weekly": "week", "monthly": "month",
                       "quarterly": "quarter", "yearly": "year", "annually": "year"}
        frequency = str(data.get("period")).casefold()
        mention = str(data.get("date_mention") or "").strip().casefold()
        if mention in frequencies and (not data.get("period") or frequency in
                                       (mention, frequencies[mention])):
            data.update(period=None, date_mention=None, requires_date_clarification=False)
        elif frequency in frequencies and not mention:
            data.update(period=None, requires_date_clarification=False)
        return data

    def response_locale(self, request: ConversationRequest):
        if self.explicit_language:
            if not self.language:
                raise ValueError("Explicit language is missing")
            return self.language, self.script_style
        if request.language_mode == "selected" or self.language is None:
            return request.language, request.script_style
        return self.language, self.script_style

    def date_query(self, text: str) -> DateQuery | None:
        if self.date_mention is None:
            # The application owns the default. Auxiliary fields such as year_reference
            # are irrelevant without a named period. Conflicting scopes still need repair.
            if self.period not in (None, DatePeriod.THIS_YEAR) or any(
                value is not None for value in (self.start_date, self.end_date, self.month, self.quarter, self.count)
            ) or (self.year is not None and self.period != DatePeriod.THIS_YEAR):
                raise ValueError("Date parameters require an exact date_mention")
            return None
        if not self.date_mention.strip() or self.date_mention.casefold() not in text.casefold():
            raise ValueError("Quote the date_mention from this message")
        if self.requires_date_clarification:
            return None
        return DateQuery.model_validate(self.model_dump(include=set(DateQuery.model_fields)))


class ExplainScenarioAction(BaseModel):
    action: Literal["explain_scenario"]


class LookBackAction(BaseModel):
    action: Literal["look_back"]
    category: SpendingCategory | None = None
    merchant: str | None = Field(default=None, min_length=1, max_length=120)
    percentage: int | None = Field(default=None, strict=True, ge=1, le=100)
    reuse_scope: bool = False


class UpcomingAction(BaseModel):
    action: Literal["upcoming_obligations"]
    horizon_days: int | None = None


class LookAheadAction(BaseModel):
    action: Literal["look_ahead"]
    what_if_kind: WhatIfKind
    what_if_amount_mention: str | None = None
    delay_days: int | None = None
    horizon_days: int | None = None


class AnalysisAction(BaseModel):
    action: Literal["financial_analysis"]
    analysis_kind: AnalysisKind
    compare_to: CompareTo | None = None
    category: SpendingCategory | SpendingGroup | None = None
    category_mention: str | None = None


class LookAheadDraft(BaseModel):
    """Unconfirmed wording to prefill the guided form. Never an engine input."""
    kind: WhatIfKind
    question: str
    amount_mention: str | None = None
    delay_days: int | None = None


class PlanningDecision(BaseModel):
    """Simple provider shape, converted to a strict executable action before use."""
    model_config = ConfigDict(extra="forbid")
    action: Literal["change_visualization", "financial_report", "spending_summary", "spending_breakdown", "look_back", "explain_scenario", "clarify", "respond", "investigate", "upcoming_obligations", "look_ahead", "financial_analysis"]
    horizon_days: int | None = Field(default=None, strict=True, ge=1, le=365)
    analysis_kind: AnalysisKind | None = None
    compare_to: CompareTo | None = None
    what_if_kind: WhatIfKind | None = None
    what_if_amount_mention: str | None = Field(default=None, max_length=60)
    delay_days: int | None = Field(default=None, strict=True, ge=1, le=60)
    scenario_focus: Literal["summary", "cash", "monthly", "gaps", "assumptions"] | None = None
    percentage: int | None = Field(default=None, strict=True, ge=1, le=100)
    merchant: str | None = Field(default=None, min_length=1, max_length=120)
    dimension: Dimension | None = None
    category_mention: str | None = None
    account_kind_mention: str | None = None
    payment_channel_mention: str | None = None
    measure: Measure | None = None
    account_kind: AccountKind | None = None
    payment_channel: PaymentChannel | None = None
    ordering: Ordering | None = None
    operation: Literal["list_months", "monthly_totals", "highest_month"] | None = None
    display: BreakdownView | None = None
    params: ShareParams | None = None
    reuse_scope: bool = False
    category: SpendingCategory | SpendingGroup | None = None
    clarification_question: str | None = Field(default=None, min_length=1, max_length=1000)
    kind: Literal["greeting", "capabilities", "financial_concept", "unsupported"] | None = None
    answer: str | None = Field(default=None, min_length=1, max_length=2000)

    @model_validator(mode="before")
    @classmethod
    def normalize_dimension(cls, value):
        if isinstance(value, dict) and value.get("dimension") in ("payment_method", "payment_mode"):
            return {**value, "dimension": "payment_channel"}
        return value

    def to_action(self, dates: DateQuery | None = None):
        if self.action == "investigate":
            return InvestigateIntent()
        if self.action in ("upcoming_obligations", "look_ahead"):
            contract = UpcomingAction if self.action == "upcoming_obligations" else LookAheadAction
            return contract.model_validate(self.model_dump(include=set(contract.model_fields)))
        if self.action == "financial_analysis":
            return AnalysisAction.model_validate(self.model_dump(include=set(AnalysisAction.model_fields)))
        if self.action == "explain_scenario":
            return ExplainScenarioAction(action=self.action)
        if self.action == "look_back":
            return LookBackAction.model_validate(self.model_dump(include=set(LookBackAction.model_fields)))
        if self.action == "change_visualization":
            return ChangeVisualization.model_validate({"action": self.action, "display": self.display})
        if self.action == "financial_report":
            return ReportPlan.model_validate(self.model_dump(include=set(ReportPlan.model_fields), exclude_none=True))
        if self.action == "spending_breakdown":
            return MonthlyPlan.model_validate(self.model_dump(include=set(MonthlyPlan.model_fields)))
        if self.action == "respond":
            action_type = DirectReplyAction
        elif self.action == "clarify":
            action_type = ClarificationAction
        else:
            action_type = SpendingAction
        # Only the selected action's fields can reach its independently validated contract.
        values = self.model_dump(mode="json", include=set(action_type.model_fields))
        if self.action == "spending_summary":
            values.update((dates or DateQuery(period=DatePeriod.THIS_YEAR)).model_dump())
            values["clarification_question"] = None
        elif self.action == "clarify":
            for field in ("category", "period", "start_date", "end_date"):
                values[field] = None
        return action_type.model_validate(values)


class ConversationPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    objectives: list[str] = Field(default_factory=list, max_length=8,
        description="Ordered user-facing questions to answer, one for a simple request.")
    plan: PlanningDecision


class LookBackNarration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    template: str = Field(min_length=1, max_length=1500,
                          description="Natural language using each required braced fact placeholder exactly once.")


class Narration(SuggestedQuestions):
    components: list[OnErrorOmit[ComponentSelection]] = Field(default_factory=list, max_length=8)
    model_config = ConfigDict(extra="forbid")
    template: str = Field(min_length=1, max_length=1500)


class InvestigationNarration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    template: str = Field(min_length=1, max_length=2500)
    explore_question: str | None = Field(default=None, min_length=5, max_length=180)


class ConversationResponse(BaseModel):
    follow_ups: list[FollowUp] = Field(default_factory=list, max_length=3)
    confidence: Confidence | None = None
    verification: Verification | None = None
    id: UUID
    status: Literal["answered", "clarification", "unsupported", "no_data"]
    answer: str
    highlights: list[str] = Field(default_factory=list, max_length=3)
    reference_date: date
    language: Language
    script_style: Literal["native", "romanized"] = "native"
    execution: ExecutionResult | None = None
    components: list[ComponentSelection] = Field(default_factory=list)
    simulation: SimulationArtifact | None = None
    look_back: LookBackResult | None = None
    look_ahead_draft: LookAheadDraft | None = None
    spending: SpendingSummary | None = None
    report: ReportResult | None = None
    monthly: Breakdown | None = None
    scope: MonthlyScope | None = None
    presentation: Presentation | None = None
    visualization_source: Literal["calculated", "model", "fallback"] = "calculated"
    narration_status: Literal["generated", "fallback"] = "generated"
