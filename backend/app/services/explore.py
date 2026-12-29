"""Bounded, on-demand suggestions over the existing supported Look Back strategy."""
import asyncio
import hashlib
import json
import logging
import httpx
from sarvamai.core import ApiError
from collections import OrderedDict
from time import monotonic
from uuid import UUID

from app.categories import SpendingCategory
from app.dates import DateQuery, resolve_period
from app.prompts import recommendation_prompt
from app.repositories.financial import FinancialRepository
from app.schemas.explore import Candidate, CandidateSelection, Recommendation, Recommendations
from app.schemas.look_back import LookBackRequest
from app.services.look_back import reduce_purchases

LABELS = {category.value: category.value.replace("_", " ") for category in SpendingCategory}
SUGGESTIBLE = {
    "food_delivery", "dining_out", "discretionary", "subscriptions", "travel",
    "shopping", "cabs", "personal_care", "fuel",
}


class ExploreRecommendations:
    def __init__(self, session_factory, gateway):
        self.factory = session_factory
        self.gateway = gateway
        self.cache = OrderedDict()
        self.pending = {}

    async def evidence(self, user_id, reference):
        start, end = resolve_period(DateQuery(period="last_n_months", count=6), reference)
        async with self.factory() as session:
            repo = FinancialRepository(session)
            if await repo.user(user_id) is None:
                raise LookupError("User not found")
            accounts = [a for a in await repo.accounts(user_id, reference)
                        if a.kind in ("bank", "cash", "credit_card") and a.currency_code == "INR"]
            ids = tuple(a.id for a in accounts)
            replay = next((a.id for a in accounts if a.kind in ("bank", "cash")), None)
            evidence = {}
            if ids:
                rows = await repo.reducible_spending_entries(user_id, ids, start, end)
                by_category = {category: [row for row in rows if row.category == category] for category in LABELS}
                for category, matching in by_category.items():
                    if category not in SUGGESTIBLE or not matching:
                        continue
                    request = LookBackRequest(category=category, percentage=30, start_date=start, end_date=end,
                                              account_ids=ids, replay_account_id=None)
                    impacts = [reduce_purchases(request, account, tuple(r for r in matching if r.account_id == account))
                               for account in ids]
                    net = sum(a.actual_net_paise for a in impacts)
                    reducible = sum(a.reduction_paise for a in impacts)
                    if net > 0 and reducible > 0:
                        evidence[category] = {
                            "net_paise": net,
                            "purchase_count": sum(r.amount_paise < 0 for r in matching),
                            "refunds_paise": sum(a.refunds_paise for a in impacts),
                            "protected_paise": sum(a.protected_paise for a in impacts),
                        }
        return start, end, ids, replay, evidence

    async def recommend(self, user_id: UUID, reference, language="en-IN"):
        start, end, ids, replay, evidence = await self.evidence(user_id, reference)
        if not evidence:
            return Recommendations(user_id=user_id, reference_date=reference, start_date=start, end_date=end,
                                   source="no_data", items=[])
        digest = hashlib.sha256(json.dumps([str(i) for i in ids] + [str(start), str(end), evidence],
                                           sort_keys=True).encode()).hexdigest()
        key = (user_id, reference, language, digest)
        cached = self.cache.get(key)
        if cached and monotonic() - cached[0] < 300:
            return cached[1].model_copy(deep=True)
        if key not in self.pending:
            async def build():
                result = await self.propose(user_id, reference, language, start, end, ids, replay, evidence)
                self.cache[key] = (monotonic(), result)
                if len(self.cache) > 64:
                    self.cache.popitem(last=False)
                return result
            self.pending[key] = asyncio.create_task(build())
        task = self.pending[key]
        try:
            return (await asyncio.shield(task)).model_copy(deep=True)
        finally:
            if task.done():
                self.pending.pop(key, None)

    async def propose(self, user, reference, language, start, end, ids, replay, evidence):
        source = "model"
        try:
            if self.gateway is None:
                raise ValueError("Provider unavailable")
            raw = await self.gateway.complete_json([
                {"role": "system", "content": recommendation_prompt({
                    "language": language, "start_date": str(start), "end_date": str(end),
                    "category_evidence": evidence,
                })},
            ], CandidateSelection.model_json_schema(), task="planning")
            candidates = CandidateSelection.model_validate(raw).candidates
            seen = set()
            for candidate in candidates:
                if candidate.category not in evidence or candidate.category in seen:
                    raise ValueError("Unsupported or duplicated proposal")
                if any(c.isdigit() for c in candidate.rationale):
                    raise ValueError("Rationale must not supply numerical claims")
                seen.add(candidate.category)
            if not candidates:
                raise ValueError("Empty proposal")
        except (ValueError, ApiError, httpx.HTTPError, TimeoutError, RuntimeError) as error:
            logging.getLogger(__name__).warning("Explore recommendation fallback: %s", type(error).__name__)
            # Suggestions remain usable during provider outages, but are explicitly labeled.
            source = "fallback"
            candidates = [Candidate(category=category, percentage=30,
                rationale="Compare an editable reduction against your recorded spending while protecting commitments.")
                for category in sorted(evidence, key=lambda k: evidence[k]["net_paise"], reverse=True)[:3]]
        items = [Recommendation(
            key=c.category, title=f"What if I spent {c.percentage}% less on {LABELS[c.category]}?",
            rationale=c.rationale,
            request=LookBackRequest(category=c.category, percentage=c.percentage, start_date=start, end_date=end,
                                    account_ids=ids, replay_account_id=replay),
            observed_net_paise=evidence[c.category]["net_paise"],
            purchase_count=evidence[c.category]["purchase_count"],
        ) for c in candidates]
        return Recommendations(user_id=user, reference_date=reference, start_date=start, end_date=end,
                               source=source, items=items)
