"""Application service for queries against pre-categorized observed expenses."""
from uuid import UUID

from app.categories import resolve_categories
from app.repositories.financial import FinancialRepository
from app.schemas.spending import SpendingEvidence, SpendingSummary, SpendingSummaryRequest


class SpendingSummaryService:
    def __init__(self, repository: FinancialRepository):
        self.repository = repository

    async def summarize(self, user_id: UUID, request: SpendingSummaryRequest) -> SpendingSummary:
        if await self.repository.user(user_id) is None:
            raise LookupError("User not found")
        accounts = await self.repository.spending_accounts(user_id, request.account_ids)
        if request.account_ids is not None:
            if len(accounts) != len(request.account_ids):
                raise LookupError("Account not found")
            if any(account.currency_code != request.currency_code for account in accounts):
                raise ValueError("Selected accounts must use the requested currency")
        selected_ids = tuple(account.id for account in accounts
                             if account.currency_code == request.currency_code)
        categories = resolve_categories(request.category)
        rows = await self.repository.spending_rows(
            user_id, selected_ids, categories, request.start_date, request.end_date,
        )
        first = rows[0] if rows else {}
        gross = int(first.get("gross_spent_paise", 0))
        refunds = int(first.get("refunds_paise", 0))
        count = int(first.get("transaction_count", 0))
        evidence = tuple(SpendingEvidence(
            id=row["id"], account_id=row["account_id"], occurred_on=row["occurred_on"],
            category=row["category"], amount_paise=row["amount_paise"],
        ) for row in rows)
        return SpendingSummary(
            user_id=user_id, category=request.category, resolved_categories=categories,
            account_ids=selected_ids, start_date=request.start_date, end_date=request.end_date,
            currency_code=request.currency_code, gross_spent_paise=gross,
            refunds_paise=refunds, net_spent_paise=gross - refunds,
            transaction_count=count, evidence=evidence, evidence_truncated=count > len(evidence),
        )
