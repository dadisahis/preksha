"""Execution-owned values and narrator-owned presentation references."""
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.visualizations.registry import (
    CATALOGUE, CIRCULAR, ComponentType, ShareParams, supports_shares,
)


class Metric(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    label: str
    unit: Literal["INR_paise", "percent", "days", "months", "date", "count"]
    value: int | str | None = None
    unavailable_reason: str | None = None
    basis: Literal["observed", "projected", "hypothetical"] = "observed"
    tone: Literal["neutral", "positive", "warning"] = "neutral"

    @model_validator(mode="after")
    def typed_value(self):
        if self.value is None:
            if not self.unavailable_reason:
                raise ValueError("Unavailable metric requires a reason")
        elif self.unit in ("INR_paise", "days", "count"):
            if type(self.value) is not int:
                raise ValueError("Integer unit requires integer value")
        elif self.unit == "date":
            if not isinstance(self.value, str):
                raise ValueError("Date metric requires an ISO string")
            date.fromisoformat(self.value)
        elif self.unit in ("percent", "months"):
            if not isinstance(self.value, str) or not Decimal(self.value).is_finite():
                raise ValueError("Percentage requires a finite decimal string")
        return self


class DailyPoint(BaseModel):
    date: date
    balance_paise: int = Field(strict=True)
    alternative_paise: int | None = Field(default=None, strict=True)


class CommitmentPoint(BaseModel):
    date: date
    amount_paise: int = Field(strict=True, ge=0)
    description: str
    direction: Literal["income", "expense"]
    status: Literal["confirmed", "anticipated"]


class GroupPoint(BaseModel):
    label: str
    value: int = Field(strict=True)


class Dataset(BaseModel):
    granularity: Literal["day", "week", "month", "quarter", "year"] | None = None
    model_config = ConfigDict(extra="forbid")
    kind: Literal["cash_flow", "comparison", "commitments", "breakdown"]
    label: str
    unit: Literal["INR_paise", "count"] = "INR_paise"
    points: list[DailyPoint] = Field(default_factory=list)
    events: list[CommitmentPoint] = Field(default_factory=list)
    rows: list[GroupPoint] = Field(default_factory=list)


    @model_validator(mode="after")
    def valid_shape(self):
        if self.kind in ("cash_flow", "comparison"):
            if self.unit != "INR_paise":
                raise ValueError("Balance series require monetary units")
            dates = [point.date for point in self.points]
            if dates != sorted(set(dates)):
                raise ValueError("Daily dates must be sorted and unique")
            if self.kind == "comparison" and any(p.alternative_paise is None for p in self.points):
                raise ValueError("Comparison requires both balances for every date")
        return self


class ExecutionContext(BaseModel):
    reference_date: date
    start_date: date | None = None
    end_date: date | None = None
    currency: Literal["INR"] = "INR"
    basis: Literal["observed", "projected", "hypothetical"] = "observed"
    assumptions: list[str] = Field(default_factory=list)


class ExecutionResult(BaseModel):
    context: ExecutionContext
    metrics: dict[str, Metric] = Field(default_factory=dict)
    datasets: dict[str, Dataset] = Field(default_factory=dict)


class ComponentSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: ComponentType
    params: ShareParams | None = None
    metric_ref: str | None = None
    dataset_ref: str | None = None
    label: str | None = Field(default=None, max_length=160)

    @model_validator(mode="after")
    def allowed_params(self):
        if self.params is not None and self.type not in CIRCULAR:
            raise ValueError("Only pie and donut accept share parameters")
        return self


def validate_selections(selections: list[dict | ComponentSelection], execution: ExecutionResult) -> list[ComponentSelection]:
    """Drop invalid selections individually, preserving useful valid components."""
    from pydantic import ValidationError
    valid = []
    seen = set()
    for raw in selections[:8]:
        try:
            item = ComponentSelection.model_validate(raw)
        except ValidationError:
            continue
        if item.label and any(char.isdigit() for char in item.label):
            continue
        key = (item.type, item.metric_ref, item.dataset_ref)
        if key in seen:
            continue
        if item.type == "kpi_card":
            metric = execution.metrics.get(item.metric_ref)
            if item.dataset_ref is not None or metric is None or metric.value is None:
                continue
        else:
            dataset = execution.datasets.get(item.dataset_ref)
            if item.metric_ref is not None or dataset is None or dataset.kind != CATALOGUE[item.type]:
                continue
            if item.type in CIRCULAR and not supports_shares(dataset.rows):
                continue
            content = {"cash_flow": dataset.points, "comparison": dataset.points,
                       "commitments": dataset.events, "breakdown": dataset.rows}
            if not content[dataset.kind]:
                continue
            if dataset.kind == "comparison" and (not dataset.points or
                any(point.alternative_paise is None for point in dataset.points)):
                continue
        seen.add(key)
        valid.append(item)
    return valid
