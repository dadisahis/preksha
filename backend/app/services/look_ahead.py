"""Build a future baseline from scoped plans and confirmed inputs; never save it."""
from datetime import timedelta
from uuid import UUID

from app.dates import current_date_in_india
from app.repositories.financial import FinancialRepository
from app.schemas.financial import ListFilters
from app.schemas.look_ahead import FutureInputEvent, LookAheadRequest, LookAheadResult
from app.schemas.simulation import CashFlowEvent, SimulationInput
from app.services.cash_flow import simulate


class LookAheadService:
    def __init__(self, repository: FinancialRepository):
        self.repository = repository

    async def run(self, user_id: UUID, request: LookAheadRequest) -> LookAheadResult:
        if request.reference_date < current_date_in_india():
            raise ValueError("Start from today or a future reference date")
        account = await self.repository.account(user_id, request.account_id)
        if account is None:
            raise LookupError("Account not found")
        if account.currency_code != "INR" or account.kind not in ("bank", "cash"):
            raise ValueError("Look Ahead requires one INR bank or cash account")
        account_view = next(a for a in await self.repository.accounts(user_id, request.reference_date)
                            if a.id == account.id)
        balance = account_view.latest_balance
        if request.opening_balance_paise is None:
            if balance is None or balance.as_of != request.reference_date or balance.balance_paise < 0:
                raise ValueError("Confirm an opening balance for the reference date; the recorded balance is missing or stale")
            opening = balance.balance_paise
            opening_source = "recorded"
        else:
            opening = request.opening_balance_paise
            opening_source = "confirmed"

        start = request.reference_date + timedelta(days=1)
        planned = await self.repository.planned_cash_flows(user_id, ListFilters(
            account_id=request.account_id, start_date=start, end_date=request.end_date,
            as_of=request.reference_date), paginate=False, currency_code="INR")
        protected = {item.id: item for item in planned}
        baseline = [FutureInputEvent(id=item.id, date=item.scheduled_date,
            direction="income" if item.direction == "inflow" else "expense",
            amount_paise=item.remaining_amount_paise, label=item.description)
            for item in planned if item.remaining_amount_paise > 0]
        baseline.extend(request.expected_events)
        ids = [item.id for item in baseline] + [item.id for item in request.scenario_events]
        if len(ids) != len(set(ids)):
            raise ValueError("Event IDs must be unique across plans and entered events")
        by_id = {item.id: item for item in baseline}
        for change in request.changes:
            original = by_id.get(change.event_id)
            if original is None:
                raise ValueError("Change must refer to an expected event in this account and period")
            plan = protected.get(change.event_id)
            if plan and original.direction == "expense":
                if change.amount_paise is not None and change.amount_paise < original.amount_paise and not plan.allows_reduction:
                    raise ValueError("This recorded obligation does not allow a reduction")
                if change.date is not None and change.date != original.date and not plan.allows_postponement:
                    raise ValueError("This recorded obligation does not allow postponement")
            if plan and original.direction == "income" and change.amount_paise is not None and change.amount_paise > original.amount_paise:
                raise ValueError("A recorded expected income cannot be increased")

        comparison = simulate(SimulationInput(
            account_id=request.account_id, mode="future", start_date=start, end_date=request.end_date,
            opening_balance_paise=opening,
            events=tuple(CashFlowEvent(id=item.id, date=item.date, direction=item.direction,
                amount_paise=item.amount_paise, label=item.label, source="anticipated") for item in baseline),
            changes=request.changes,
            added_events=tuple(CashFlowEvent(id=item.id, date=item.date, direction=item.direction,
                amount_paise=item.amount_paise, label=item.label, source="hypothetical")
                for item in request.scenario_events),
        ))
        notes = ["Projection uses only the listed account, remaining planned flows and confirmed inputs.",
                 "Unlisted future income and expenses are excluded; this is not a guarantee of affordability."]
        if opening_source == "confirmed":
            notes.append("The opening balance was supplied by the user, not verified against the ledger.")
        if any(change.date and change.date > request.end_date for change in request.changes):
            notes.append("An event moved beyond the horizon remains an outstanding obligation, not a saving.")
        return LookAheadResult(request=request, opening_balance_paise=opening,
            opening_source=opening_source, recorded_balance_date=balance.as_of if balance else None,
            baseline_events=tuple(baseline), comparison=comparison, notes=tuple(notes))
