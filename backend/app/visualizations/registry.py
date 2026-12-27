"""Canonical wire keys shared by planning, validation and the renderer."""
from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict

CircularView = Literal["pie", "donut"]
BreakdownView = Literal["table", "bar", "line", CircularView]
ComponentType = Literal["kpi_card", "cash_flow", "scenario_comparison",
                        "commitments_timeline", BreakdownView]

CATALOGUE = {
    "kpi_card": "metric",
    "cash_flow": "cash_flow",
    "scenario_comparison": "comparison",
    "commitments_timeline": "commitments",
    **dict.fromkeys(get_args(BreakdownView), "breakdown"),
}
CIRCULAR = get_args(CircularView)


class ShareParams(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    show_percentage: bool = True
    show_legend: bool = True


def supports_shares(rows):
    return any(row.value > 0 for row in rows) and all(row.value >= 0 for row in rows)
