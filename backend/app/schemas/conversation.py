"""Validated conversation contracts for the first spending-query path."""
from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, OnErrorOmit, RootModel, model_validator

from app.schemas.visualization import ExecutionResult, ComponentSelection
from app.tools.report import ReportSpec, ReportResult, Dimension, Measure, Ordering
from app.tools.breakdown import MonthlyScope, Breakdown
from app.categories import SpendingCategory, SpendingGroup
from app.dates import DatePeriod, DateQuery, YearReference, current_date_in_india
from app.schemas.spending import SpendingSummary

Language = Literal[
    "en-IN", "hi-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN",
    "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN",
]


class HistoryMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)



class ConversationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=2000)
    reference_date: date = Field(default_factory=current_date_in_india)
    language: Language = "en-IN"
    language_mode: Literal["auto", "selected"] = "auto"
    script_style: Literal["native", "romanized"] = "native"
    account_ids: tuple[UUID, ...] | None = Field(default=None, min_length=1)
    previous_scope: MonthlyScope | None = None
    history: tuple[HistoryMessage, ...] = Field(default=(), max_length=10)

    @model_validator(mode="after")
    def validate_request(self):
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
    display: Literal["table", "bar", "line"] | None
    reuse_scope: bool


class Presentation(BaseModel):
    type: Literal["bar", "line", "table"]
    dataset: Literal["months", "evidence", "report"]
    x_key: Literal["month", "occurred_on", "label"]
    y_key: Literal["net_paise", "amount_paise", "value"]
    unit: Literal["INR_paise", "count"] = "INR_paise"


class InterpreterReply(BaseModel):
    components: list[OnErrorOmit[ComponentSelection]] = Field(default_factory=list, max_length=8)
    answer: str = Field(min_length=1, max_length=2000)


class ReportPlan(ReportSpec):
    action: Literal["financial_report"]
    display: Literal["table", "bar", "line"] | None = None
    reuse_scope: bool = False


class PlanningDecision(BaseModel):
    """Simple provider shape, converted to a strict executable action before use."""
    model_config = ConfigDict(extra="forbid")
    action: Literal["financial_report", "spending_summary", "spending_breakdown", "clarify", "respond"]
    dimension: Dimension | None = None
    measure: Measure | None = None
    ordering: Ordering | None = None
    operation: Literal["list_months", "monthly_totals", "highest_month"] | None = None
    display: Literal["table", "bar", "line"] | None = None
    reuse_scope: bool = False
    category: SpendingCategory | SpendingGroup | None = None
    period: DatePeriod | None = None
    start_date: date | None = None
    end_date: date | None = None
    month: int | None = Field(default=None, ge=1, le=12, strict=True)
    year: int | None = Field(default=None, ge=1, le=9999, strict=True)
    year_reference: YearReference | None = None
    quarter: int | None = Field(default=None, ge=1, le=4, strict=True)
    count: int | None = Field(default=None, ge=1, le=3660, strict=True)
    clarification_question: str | None = Field(default=None, min_length=1, max_length=1000)
    kind: Literal["greeting", "capabilities", "financial_concept", "unsupported"] | None = None
    answer: str | None = Field(default=None, min_length=1, max_length=2000)

    def to_action(self):
        if self.action == "financial_report":
            if self.period is not None:
                DateQuery.model_validate(self.model_dump(include=set(DateQuery.model_fields)))
            return ReportPlan.model_validate(self.model_dump(include=set(ReportPlan.model_fields), exclude_none=True))
        if self.action == "spending_breakdown":
            if self.period is not None:
                DateQuery.model_validate(self.model_dump(include=set(DateQuery.model_fields)))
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
            values["clarification_question"] = None
        elif self.action == "clarify":
            for field in ("category", "period", "start_date", "end_date"):
                values[field] = None
        return action_type.model_validate(values)


class ConversationPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    language: Language
    script_style: Literal["native", "romanized"]
    plan: PlanningDecision


class Narration(BaseModel):
    components: list[OnErrorOmit[ComponentSelection]] = Field(default_factory=list, max_length=8)
    model_config = ConfigDict(extra="forbid")
    template: str = Field(min_length=1, max_length=1500)


class ConversationResponse(BaseModel):
    id: UUID
    status: Literal["answered", "clarification"]
    answer: str
    reference_date: date
    language: Language
    execution: ExecutionResult | None = None
    components: list[ComponentSelection] = Field(default_factory=list)
    spending: SpendingSummary | None = None
    report: ReportResult | None = None
    monthly: Breakdown | None = None
    scope: MonthlyScope | None = None
    presentation: Presentation | None = None
    narration_status: Literal["generated", "fallback"] = "generated"
