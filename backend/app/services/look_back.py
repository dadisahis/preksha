"""Read-only historical replay. Never persist the hypothetical purchase amounts."""
from collections import defaultdict
from datetime import date, timedelta
from uuid import UUID

from app.dates import current_date_in_india
from app.repositories.financial import FinancialRepository
from app.schemas.look_back import (
    AccountImpact, LookBackRequest, LookBackResult, ObservedEntry, PurchaseChange,
)
from app.schemas.simulation import CashFlowEvent, EventChange, SimulationInput
from app.services.cash_flow import simulate


def reduce_purchases(request: LookBackRequest, account_id: UUID,
                     entries: tuple[ObservedEntry, ...]) -> AccountImpact:
    """Allocate a retrospective net reduction using cumulative half-up rounding."""
    if account_id not in request.account_ids:
        raise ValueError("Account outside request")
    purchases = []
    refunds = protected = 0
    for row in entries:
        if row.account_id != account_id or not request.start_date <= row.occurred_on <= request.end_date:
            raise ValueError("Entry outside account or period")
        if row.kind != "expense" or row.category != request.category or (
            request.merchant and (row.merchant or "").strip().casefold() != request.merchant.strip().casefold()
        ):
            continue
        if row.amount_paise > 0:
            refunds += row.amount_paise
        elif row.protected:
            protected -= row.amount_paise
        else:
            purchases.append(row)

    eligible = -sum(r.amount_paise for r in purchases)
    net = eligible + protected - refunds
    target = min(eligible, (max(net, 0) * request.percentage + 50) // 100)
    changes = []
    running = allocated = 0
    for row in sorted(purchases, key=lambda r: (r.occurred_on, r.id)):
        running -= row.amount_paise
        cumulative = (running * target + eligible // 2) // eligible
        delta = cumulative - allocated
        allocated = cumulative
        if delta:
            changes.append(PurchaseChange(
                entry_id=row.id, occurred_on=row.occurred_on,
                original_paise=-row.amount_paise, hypothetical_paise=-row.amount_paise - delta,
            ))
    return AccountImpact(
        account_id=account_id, purchases_paise=eligible + protected, refunds_paise=refunds,
        protected_paise=protected, actual_net_paise=net, hypothetical_net_paise=net - allocated,
        reduction_paise=allocated, changes=tuple(changes),
    )


def _observed_event(row: ObservedEntry) -> CashFlowEvent:
    if row.kind == "income" and row.amount_paise > 0:
        direction = "income"
    elif row.kind == "expense" and row.amount_paise < 0:
        direction = "expense"
    else:
        direction = "other_inflow" if row.amount_paise > 0 else "other_outflow"
    return CashFlowEvent(id=row.id, date=row.occurred_on, direction=direction,
                         amount_paise=abs(row.amount_paise), label=row.category or row.kind,
                         source="observed")


class LookBackService:
    def __init__(self, repository: FinancialRepository):
        self.repository = repository

    async def run(self, user_id: UUID, request: LookBackRequest, *, as_of: date | None = None) -> LookBackResult:
        if request.end_date > (as_of or current_date_in_india()):
            raise ValueError("Historical replay cannot include future dates")
        if request.start_date == date.min:
            raise ValueError("Missing preceding calendar day")
        before = request.start_date - timedelta(days=1)
        accounts = {a.id: a for a in await self.repository.accounts(user_id, before)}
        for account_id in request.account_ids:
            account = accounts.get(account_id)
            if not account:
                raise LookupError("Account not found")
            if account.currency_code != "INR" or account.kind not in ("bank", "cash", "credit_card"):
                raise ValueError("Select INR bank, cash or credit card accounts")
        selected = request.replay_account_id
        if selected and accounts[selected].kind not in ("bank", "cash"):
            raise ValueError("Cash replay requires a bank or cash account")

        grouped = defaultdict(list)
        for row in await self.repository.look_back_entries(user_id, request):
            grouped[row.account_id].append(row)
        impacts = tuple(reduce_purchases(request, key, tuple(grouped[key])) for key in request.account_ids)
        actual = sum(a.actual_net_paise for a in impacts)
        saved = sum(a.reduction_paise for a in impacts)
        notes = ["Retrospective estimate using recorded entries only. Refunds remain unchanged."]
        if request.merchant:
            notes.append("Only purchases matching merchant '" + request.merchant + "' were changed.")
        if any(accounts[key].kind == "credit_card" for key in request.account_ids):
            notes.append("Card purchase reductions do not imply an immediate cash balance change.")
        if any(a.protected_paise for a in impacts):
            notes.append("Protected commitments were excluded from purchase edits.")
        if not saved:
            notes.append("No reducible net spending at this percentage.")
        replay = None
        if selected:
            notes.append("Cash replay covers only the selected account. Transfers and card payments stay unchanged.")
            opening = accounts[selected].latest_balance
            if not opening or opening.as_of != before or opening.balance_paise < 0:
                notes.append("Cash replay unavailable without a nonnegative prior-day closing balance.")
            else:
                impact = next(a for a in impacts if a.account_id == selected)
                replay = simulate(SimulationInput(
                    account_id=selected, mode="historical", start_date=request.start_date,
                    end_date=request.end_date, opening_balance_paise=opening.balance_paise,
                    events=tuple(_observed_event(r) for r in grouped[selected]),
                    changes=tuple(EventChange(event_id=c.entry_id, amount_paise=c.hypothetical_paise)
                                  for c in impact.changes),
                ))
                closing = next(a.latest_balance for a in await self.repository.accounts(
                    user_id, request.end_date) if a.id == selected)
                if not closing or closing.as_of != request.end_date:
                    notes.append("No period-end snapshot to verify the recorded closing balance.")
                elif closing.balance_paise != replay.baseline.days[-1].closing_balance_paise:
                    replay = None
                    notes.append("Cash replay withheld because the closing balance did not reconcile.")
        return LookBackResult(request=request, accounts=impacts, actual_net_paise=actual,
                              hypothetical_net_paise=actual - saved, reduction_paise=saved,
                              replay=replay, notes=tuple(notes))
