"""Explicit, user-reviewed inputs for a bounded future cash-flow comparison."""
from datetime import date, timedelta
from typing import Literal
from uuid import UUID

from pydantic import Field, model_validator

from app.schemas.simulation import Contract, EventChange, NonnegativePaise, SimulationResult


class FutureInputEvent(Contract):
    id: UUID
    date: date
    direction: Literal["income", "expense"]
    amount_paise: int = Field(strict=True, gt=0)
    label: str = Field(min_length=1, max_length=120)


class LookAheadRequest(Contract):
    account_id: UUID
    reference_date: date
    end_date: date
    opening_balance_paise: NonnegativePaise | None = None
    expected_events: tuple[FutureInputEvent, ...] = ()
    scenario_events: tuple[FutureInputEvent, ...] = ()
    changes: tuple[EventChange, ...] = ()
    assumptions_confirmed: bool = False

    @model_validator(mode="after")
    def validate_horizon(self):
        start = self.reference_date + timedelta(days=1)
        if not 1 <= (self.end_date - start).days + 1 <= 60:
            raise ValueError("Look Ahead supports 1 to 60 days after the reference date")
        if len(self.expected_events) + len(self.scenario_events) > 100:
            raise ValueError("Choose at most 100 user-entered events")
        ids = [event.id for event in (*self.expected_events, *self.scenario_events)]
        if len(ids) != len(set(ids)):
            raise ValueError("User-entered event IDs must be distinct")
        if not self.scenario_events and not self.changes:
            raise ValueError("Add a planned decision or change an expected event")
        if not self.assumptions_confirmed:
            raise ValueError("Review and confirm the expected income and obligations first")
        for event in (*self.expected_events, *self.scenario_events):
            if not start <= event.date <= self.end_date:
                raise ValueError("Entered event dates must be inside the horizon")
        return self


class LookAheadResult(Contract):
    request: LookAheadRequest
    opening_balance_paise: NonnegativePaise
    opening_source: Literal["recorded", "confirmed"]
    recorded_balance_date: date | None
    baseline_events: tuple[FutureInputEvent, ...]
    comparison: SimulationResult
    notes: tuple[str, ...]
