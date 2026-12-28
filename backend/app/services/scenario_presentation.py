"""Calculated KPI catalogue and bounded, validated presentation selection."""
import asyncio
import hashlib
import json
import logging
from collections import OrderedDict
from datetime import date

import httpx
from sarvamai.core import ApiError

from app.prompts import scenario_presentation_prompt
from app.schemas.explore import PresentationSelection
from app.schemas.look_back import ScenarioPresentation
from app.schemas.visualization import (
    ExecutionContext, ExecutionResult, Metric, Dataset, DailyPoint, GroupPoint,
    ComponentSelection, validate_selections,
)
from app.visualizations.registry import CATALOGUE, CIRCULAR, supports_shares


def calculated_presentation(result, reference_date):
    execution = ExecutionResult(context=ExecutionContext(
        reference_date=reference_date, start_date=result.request.start_date, end_date=result.request.end_date,
        basis="observed", assumptions=list(result.notes)))
    def metric(key, label, value, unit="INR_paise", basis="hypothetical", tone="neutral"):
        execution.metrics[key] = Metric(label=label, value=value, unit=unit, basis=basis, tone=tone)
    metric("actual", "Recorded category spending", result.actual_net_paise, basis="observed")
    metric("hypothetical", "Hypothetical category spending", result.hypothetical_net_paise)
    metric("reduction", "Expense reduction", result.reduction_paise, tone="positive")
    metric("changed_purchase_count", "Purchases adjusted", sum(len(a.changes) for a in result.accounts), "count")
    metric("refunds", "Recorded refunds kept unchanged", sum(a.refunds_paise for a in result.accounts), basis="observed")
    metric("protected", "Protected purchase cost", sum(a.protected_paise for a in result.accounts), basis="observed")
    month = date(result.request.start_date.year, result.request.start_date.month, 1)
    months = {}
    while month <= result.request.end_date:
        months[month.strftime("%Y-%m")] = 0
        month = date(month.year + (month.month == 12), 1 if month.month == 12 else month.month + 1, 1)
    for account in result.accounts:
        for change in account.changes:
            months[change.occurred_on.strftime("%Y-%m")] += change.original_paise - change.hypothetical_paise
    execution.datasets["monthly_reduction"] = Dataset(kind="breakdown", label="Monthly expense reduction",
        granularity="month", rows=[GroupPoint(label=k, value=v) for k,v in months.items()])
    execution.datasets["spending_comparison"] = Dataset(kind="breakdown", label="Recorded and hypothetical category spending",
        rows=[GroupPoint(label="Recorded", value=result.actual_net_paise),
              GroupPoint(label="Hypothetical", value=result.hypothetical_net_paise)])
    core = [ComponentSelection(type="kpi_card", metric_ref=k) for k in ("actual", "hypothetical", "reduction")]
    extras = []
    if result.replay:
        replay = result.replay
        metric("cash_improvement", "Additional closing cash", replay.ending_balance_difference_paise, tone="positive")
        core.append(ComponentSelection(type="kpi_card", metric_ref="cash_improvement"))
        metric("baseline_closing", "Recorded account closing balance", replay.baseline.days[-1].closing_balance_paise, basis="observed")
        metric("hypothetical_closing", "Hypothetical account closing balance", replay.scenario.days[-1].closing_balance_paise)
        metric("minimum_balance", "Lowest hypothetical daily balance", min(d.closing_balance_paise for d in replay.scenario.days))
        metric("peak_shortfall", "Peak hypothetical funding shortfall", max(d.funding_required_paise for d in replay.scenario.days),
               tone="warning" if replay.scenario.gaps else "neutral")
        metric("deficit_days", "Hypothetical days below zero", sum(d.funding_required_paise > 0 for d in replay.scenario.days),
               "days", tone="warning" if replay.scenario.gaps else "neutral")
        execution.datasets["comparison"] = Dataset(kind="comparison", label="Daily recorded and hypothetical balances",
            points=[DailyPoint(date=a.date, balance_paise=a.closing_balance_paise, alternative_paise=b.closing_balance_paise)
                    for a,b in zip(replay.baseline.days,replay.scenario.days)])
        if replay.scenario.gaps:
            extras = [ComponentSelection(type="kpi_card", metric_ref=k) for k in ("peak_shortfall", "deficit_days")]
    return ScenarioPresentation(execution=execution, components=tuple(core+extras))


class ScenarioPresentationService:
    def __init__(self, gateway):
        self.gateway = gateway
        self.cache = OrderedDict()
        self.pending = {}

    async def select(self, result, reference_date):
        key = hashlib.sha256(result.model_dump_json().encode() + str(reference_date).encode()).hexdigest()
        if key in self.cache:
            return self.cache[key].model_copy(deep=True)
        if key not in self.pending:
            self.pending[key] = asyncio.create_task(self._select(result, reference_date))
        task = self.pending[key]
        try:
            selected = await asyncio.shield(task)
            self.cache[key] = selected
            if len(self.cache) > 64:
                self.cache.popitem(last=False)
            return selected.model_copy(deep=True)
        finally:
            if task.done():
                self.pending.pop(key, None)

    async def _select(self, result, reference):
        baseline = calculated_presentation(result, reference)
        execution = baseline.execution
        core = {item.metric_ref for item in baseline.components}
        try:
            if self.gateway is None:
                raise ValueError("Provider unavailable")
            context = {
                "scenario": {"type": "look_back", "category": result.request.category,
                             "percentage": result.request.percentage},
                "registry": CATALOGUE,
                "metrics": {k:v.model_dump(mode="json") for k,v in execution.metrics.items()},
                "datasets": {k:{"kind":v.kind,"label":v.label,"unit":v.unit} for k,v in execution.datasets.items()},
            }
            raw = await self.gateway.complete_json([{"role":"system","content":scenario_presentation_prompt(context)}],
                                                  PresentationSelection.model_json_schema(), task="planning")
            proposed = PresentationSelection.model_validate(raw)
            selected = []
            for item in validate_selections([item.model_dump() for item in proposed.components], execution):
                if item.metric_ref in core or item.dataset_ref == "comparison":
                    continue
                if item.type in CIRCULAR and not supports_shares(execution.datasets[item.dataset_ref].rows):
                    continue
                # Keep canonical labels so an AI label cannot change the meaning of a fact.
                selected.append(item.model_copy(update={"label": None}))
            if proposed.components and not selected:
                raise ValueError("No compatible additional presentation references")
            return baseline.model_copy(update={"components": (*baseline.components, *selected[:max(0, 8-len(baseline.components))]), "source": "model"})
        except (ValueError, ApiError, httpx.HTTPError, TimeoutError, RuntimeError) as error:
            logging.getLogger(__name__).warning("Presentation selection fallback: %s", str(error)[:600] if isinstance(error, ValueError) else type(error).__name__)
            return baseline.model_copy(update={"source":"fallback"})
