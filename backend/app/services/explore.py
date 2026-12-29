"""Bounded, on-demand suggestions over the existing supported Look Back strategy."""
import asyncio
import hashlib
import json
import logging
import httpx
from sarvamai.core import ApiError
from collections import OrderedDict
from datetime import timedelta
from time import monotonic
from uuid import UUID

from app.categories import SpendingCategory
from app.dates import DateQuery, resolve_period
from app.prompts import look_ahead_recommendation_prompt, recommendation_prompt
from app.repositories.financial import FinancialRepository
from app.schemas.explore import (
    Candidate, CandidateSelection, LookAheadCandidate, LookAheadCandidateSelection,
    LookAheadRecommendation, LookAheadRecommendations, Recommendation, Recommendations,
)
from app.schemas.financial import ListFilters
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
        self.look_ahead_cache = OrderedDict()
        self.look_ahead_pending = {}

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

    async def look_ahead_evidence(self, user_id, reference):
        async with self.factory() as session:
            repo = FinancialRepository(session)
            if await repo.user(user_id) is None:
                raise LookupError("User not found")
            accounts = [a for a in await repo.accounts(user_id, reference)
                        if a.kind in ("bank", "cash") and a.currency_code == "INR"]
            selected = next((a for a in accounts if a.latest_balance is not None), accounts[0] if accounts else None)
            if selected is None:
                return None, {}
            start = reference + timedelta(days=1)
            end = reference + timedelta(days=60)
            planned = await repo.planned_cash_flows(
                user_id,
                ListFilters(account_id=selected.id, start_date=start, end_date=end, as_of=reference, limit=1000),
                paginate=False,
                currency_code="INR",
            )
            incomings = [item for item in planned if item.direction == "inflow" and item.remaining_amount_paise > 0]
            outflows = [item for item in planned if item.direction == "outflow" and item.remaining_amount_paise > 0]
            postponable = [item for item in outflows if item.allows_postponement]
            reducible_plans = [item for item in outflows if item.allows_reduction]
            subscriptions = [item for item in reducible_plans
                             if (item.category or "").casefold() == "subscriptions"
                             or "subscription" in item.description.casefold()]
            historical_start, historical_end = resolve_period(
                DateQuery(period="last_n_months", count=3), reference)
            account_ids = tuple(a.id for a in accounts)
            recent = await repo.reducible_spending_entries(
                user_id, account_ids, historical_start, historical_end)
            reducible_history = sum(
                1 for row in recent
                if row.category in SUGGESTIBLE and row.amount_paise < 0 and not row.protected
            )
            evidence = {
                "account_count": len(accounts),
                "opening_balance_known": selected.latest_balance is not None,
                "incoming_count": len(incomings),
                "outflow_count": len(outflows),
                "postponable_count": len(postponable),
                "subscription_count": len(subscriptions),
                "reducible_plan_count": len(reducible_plans),
                "reducible_history_count": reducible_history,
                "available_kinds": {
                    "income_delay": len(incomings) > 0,
                    "purchase_postponement": len(postponable) > 0,
                    "subscription_pause": len(subscriptions) > 0,
                    "spending_reduction": reducible_history > 0 or len(reducible_plans) > 0,
                    "cash_buffer": True,
                },
            }
        return selected, evidence

    async def look_ahead_recommend(self, user_id, reference, language="en-IN"):
        selected, evidence = await self.look_ahead_evidence(user_id, reference)
        if selected is None:
            return LookAheadRecommendations(
                user_id=user_id, reference_date=reference, source="no_data", items=[])
        digest = hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()
        key = (user_id, reference, language, digest)
        cached = self.look_ahead_cache.get(key)
        if cached and monotonic() - cached[0] < 300:
            return cached[1].model_copy(deep=True)
        if key not in self.look_ahead_pending:
            async def build():
                result = await self._propose_look_ahead(
                    user_id, reference, language, selected.id, evidence)
                self.look_ahead_cache[key] = (monotonic(), result)
                if len(self.look_ahead_cache) > 64:
                    self.look_ahead_cache.popitem(last=False)
                return result
            self.look_ahead_pending[key] = asyncio.create_task(build())
        task = self.look_ahead_pending[key]
        try:
            return (await asyncio.shield(task)).model_copy(deep=True)
        finally:
            if task.done():
                self.look_ahead_pending.pop(key, None)

    async def _propose_look_ahead(self, user, reference, language, account_id, evidence):
        source = "model"
        try:
            if self.gateway is None:
                raise ValueError("Provider unavailable")
            raw = await self.gateway.complete_json([
                {"role": "system", "content": look_ahead_recommendation_prompt({
                    "language": language,
                    "reference_date": str(reference),
                    "look_ahead_evidence": evidence,
                })},
            ], LookAheadCandidateSelection.model_json_schema(), task="planning")
            candidates = LookAheadCandidateSelection.model_validate(raw).candidates
            if not candidates:
                raise ValueError("Empty Look Ahead proposal")
            seen = set()
            available = evidence["available_kinds"]
            for candidate in candidates:
                if not available[candidate.kind] or candidate.kind in seen:
                    raise ValueError("Unsupported or duplicated Look Ahead proposal")
                if any(character.isdigit() for character in candidate.rationale):
                    raise ValueError("Rationale must not supply numerical claims")
                if candidate.kind in ("spending_reduction", "subscription_pause"):
                    if candidate.reduction_percentage is None:
                        raise ValueError("Reduction scenarios need a percentage")
                elif candidate.reduction_percentage is not None:
                    raise ValueError("This kind does not use a reduction percentage")
                seen.add(candidate.kind)
        except (ValueError, ApiError, httpx.HTTPError, TimeoutError, RuntimeError) as error:
            logging.getLogger(__name__).warning("Look Ahead recommendation fallback: %s", type(error).__name__)
            source = "fallback"
            candidates = self._fallback_look_ahead_candidates(evidence)
        titles = {
            "income_delay": "What if an expected payment arrives later?",
            "purchase_postponement": "What if I moved a planned purchase?",
            "subscription_pause": "What if I paused a subscription?",
            "spending_reduction": "What if discretionary spending was lower?",
            "cash_buffer": "How can I protect cash for upcoming costs?",
        }
        items = [LookAheadRecommendation(
            key=candidate.kind,
            kind=candidate.kind,
            title=titles[candidate.kind],
            rationale=candidate.rationale,
            account_id=account_id,
            horizon_days=candidate.horizon_days,
            reduction_percentage=candidate.reduction_percentage,
        ) for candidate in candidates]
        return LookAheadRecommendations(
            user_id=user, reference_date=reference, source=source, items=items)

    @staticmethod
    def _fallback_look_ahead_candidates(evidence):
        available = evidence["available_kinds"]
        candidates = []
        for kind, rationale in (
            ("income_delay", "Compare a later receipt with your currently listed obligations."),
            ("purchase_postponement", "Test moving a supported purchase while protecting essential commitments."),
            ("subscription_pause", "Compare an editable pause with the recorded plan."),
            ("spending_reduction", "Explore a lower discretionary amount instead of changing essential costs."),
            ("cash_buffer", "Review whether a planned buffer leaves enough room for known commitments."),
        ):
            if available[kind]:
                candidates.append(LookAheadCandidate(
                    kind=kind,
                    horizon_days=30,
                    reduction_percentage=20 if kind in ("subscription_pause", "spending_reduction") else None,
                    rationale=rationale,
                ))
            if len(candidates) == 3:
                break
        return candidates
