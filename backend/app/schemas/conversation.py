"""Validated conversation contracts for the first spending-query path."""
from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, RootModel, model_validator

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
    answer: str = Field(min_length=1, max_length=2000)


class SpendingPlan(RootModel[SpendingAction | ClarificationAction | DirectReplyAction]):
    pass


class PlanningDecision(BaseModel):
    """Simple provider shape, converted to a strict executable action before use."""
    model_config = ConfigDict(extra="forbid")
    action: Literal["spending_summary", "clarify", "respond"]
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
    model_config = ConfigDict(extra="forbid")
    template: str = Field(min_length=1, max_length=1500)


class ConversationResponse(BaseModel):
    id: UUID
    status: Literal["answered", "clarification"]
    answer: str
    reference_date: date
    language: Language
    spending: SpendingSummary | None = None
    narration_status: Literal["generated", "fallback"] = "generated"
