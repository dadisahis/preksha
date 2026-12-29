"""Bounded multi-question plans; model requests evidence, Python owns results."""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.dates import DateQuery
from app.services.financial_query import ReportSpec


class ReportTask(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z][a-z0-9_]{0,23}$")
    question: str = Field(min_length=5, max_length=180)
    kind: Literal["report"] = "report"
    report: ReportSpec
    date_query: DateQuery | None = None
    category_mention: str | None = None
    account_kind_mention: str | None = None
    payment_channel_mention: str | None = None


class CashBalanceTask(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z][a-z0-9_]{0,23}$")
    question: str = Field(min_length=5, max_length=180)
    kind: Literal["cash_balance"] = "cash_balance"


class RunwayTask(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z][a-z0-9_]{0,23}$")
    question: str = Field(min_length=5, max_length=180)
    kind: Literal["runway"] = "runway"
    spending_task_id: str
    cash_task_id: str
    duration_months: int | None = Field(default=None, strict=True, ge=1, le=24)


InvestigationTask = Annotated[
    ReportTask | CashBalanceTask | RunwayTask,
    Field(discriminator="kind"),
]


class InvestigationAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["investigate"] = "investigate"
    tasks: list[InvestigationTask] = Field(min_length=2, max_length=6)

    @model_validator(mode="after")
    def ordered_dependencies(self):
        previous: dict[str, ReportTask | CashBalanceTask | RunwayTask] = {}
        report_signatures = set()
        seen_cash = seen_runway = False
        for task in self.tasks:
            if task.id in previous:
                raise ValueError("Investigation task IDs must be unique")
            if isinstance(task, RunwayTask):
                if seen_runway:
                    raise ValueError("Use one runway calculation per investigation")
                seen_runway = True
                spend = previous.get(task.spending_task_id)
                cash = previous.get(task.cash_task_id)
                if not isinstance(spend, ReportTask) or spend.report.measure != "net_spending" or spend.report.dimension != "month":
                    raise ValueError("Runway needs an earlier monthly net-spending report")
                if not isinstance(cash, CashBalanceTask):
                    raise ValueError("Runway needs an earlier cash-balance task")
            elif isinstance(task, ReportTask):
                signature = (task.report.model_dump_json(), task.date_query.model_dump_json() if task.date_query else None)
                if signature in report_signatures:
                    raise ValueError("Do not repeat an equivalent report task")
                report_signatures.add(signature)
            elif isinstance(task, CashBalanceTask):
                if seen_cash:
                    raise ValueError("Reuse one current cash read")
                seen_cash = True
            previous[task.id] = task
        return self


class InvestigateIntent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["investigate"] = "investigate"
    objectives: list[str] = Field(default_factory=list, max_length=8)
