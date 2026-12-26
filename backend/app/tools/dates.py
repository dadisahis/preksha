"""Registry adapter over the shared deterministic calendar module."""
from datetime import date

from pydantic import BaseModel, ConfigDict

from app.dates import DatePeriod, DateQuery, resolve_period
from app.tools.registry import ToolContext


class ResolvedDateRange(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    period: DatePeriod
    reference_date: date
    start_date: date
    end_date: date
    timezone: str = "Asia/Kolkata"


class ResolveDateRangeTool:
    name = "resolve_date_range"
    description = (
        "Resolve validated date labels to inclusive dates before any dated financial lookup. "
        "Use symbolic periods and year references rather than calculating dates or years. "
        "The application supplies the reference date. Missing essential parameters require clarification."
    )
    input_schema = DateQuery

    async def execute(self, arguments: DateQuery, context: ToolContext) -> ResolvedDateRange:
        resolved = resolve_period(arguments, context.reference_date)
        return ResolvedDateRange(
            period=arguments.period, reference_date=context.reference_date,
            start_date=resolved.start_date, end_date=resolved.end_date,
        )
