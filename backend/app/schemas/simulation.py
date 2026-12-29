"""Validated contracts for daily, single-account cash flow calculations."""
from datetime import date as Date
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

Paise = Annotated[int, Field(strict=True)]
NonnegativePaise = Annotated[int, Field(strict=True, ge=0)]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class CashFlowEvent(Contract):
    id: UUID
    date: Date
    direction: Literal["income", "expense", "other_inflow", "other_outflow"]
    amount_paise: Annotated[int, Field(strict=True, gt=0)]
    label: str = Field(min_length=1)
    source: Literal["observed", "anticipated", "commitment", "hypothetical"]


class EventChange(Contract):
    event_id: UUID
    date: Date | None = None
    amount_paise: NonnegativePaise | None = None

    @model_validator(mode="after")
    def require_change(self):
        if self.date is None and self.amount_paise is None:
            raise ValueError("An event change needs a date or amount")
        return self


class SimulationInput(Contract):
    account_id: UUID
    mode: Literal["historical", "future"]
    start_date: Date
    end_date: Date
    opening_balance_paise: NonnegativePaise
    events: tuple[CashFlowEvent, ...]
    changes: tuple[EventChange, ...] = ()
    added_events: tuple[CashFlowEvent, ...] = ()

    @model_validator(mode="after")
    def validate_timeline(self):
        days = (self.end_date - self.start_date).days + 1
        if days < 1:
            raise ValueError("End date must be on or after start date")
        if self.mode == "future" and days > 60:
            raise ValueError("Future simulations support up to 60 inclusive days")
        ids = [event.id for event in (*self.events, *self.added_events)]
        if len(set(ids)) != len(ids):
            raise ValueError("Event IDs must be unique")
        changed_ids = [change.event_id for change in self.changes]
        if len(set(changed_ids)) != len(changed_ids):
            raise ValueError("Combine edits to the same event into one change")
        if not set(changed_ids).issubset(event.id for event in self.events):
            raise ValueError("Every change must reference an input event")
        allowed_sources = {"observed", "commitment"} if self.mode == "historical" else {"anticipated"}
        for event in self.events:
            if event.source not in allowed_sources:
                raise ValueError("Event source must match simulation mode")
            if not self.start_date <= event.date <= self.end_date:
                raise ValueError("Baseline events must fall within the simulation period")
        for event in self.added_events:
            if event.source != "hypothetical" or not self.start_date <= event.date <= self.end_date:
                raise ValueError("Hypothetical events must fall within the simulation period")
        for change in self.changes:
            if change.date is not None and change.date < self.start_date:
                raise ValueError("A changed event cannot precede the opening balance")
        return self


class DailyBalance(Contract):
    date: Date
    opening_balance_paise: Paise
    income_paise: NonnegativePaise
    expenses_paise: NonnegativePaise
    other_net_paise: Paise = 0
    closing_balance_paise: Paise
    funding_required_paise: NonnegativePaise


class FundingGap(Contract):
    start_date: Date
    last_shortfall_date: Date
    recovery_date: Date | None
    duration_days: int
    peak_shortfall_paise: NonnegativePaise


class TimelineResult(Contract):
    days: tuple[DailyBalance, ...]
    gaps: tuple[FundingGap, ...]


class SimulationResult(Contract):
    baseline: TimelineResult
    scenario: TimelineResult
    ending_balance_difference_paise: Paise
    applied_changes: tuple[EventChange, ...]
    added_events: tuple[CashFlowEvent, ...] = ()
