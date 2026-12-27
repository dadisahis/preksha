"""Compatibility adapter for the shared historical query service."""
from datetime import date
from typing import Literal

from pydantic import BaseModel

from app.services.financial_query import (
    METRICS, Dimension, FinancialQueryService, Measure, Ordering, ReportRequest, ReportSpec,
    compile_report, validate_report_sql,
)


class ReportRow(BaseModel):
    label: str
    value: int


class ReportResult(BaseModel):
    spec: ReportSpec
    rows: list[ReportRow]
    total: int
    first_record: date | None
    last_record: date | None
    unit: Literal["INR_paise", "count"]


class ReportTool:
    name = "financial_report"
    description = "Query observed history using the measures, dimensions and filters in financial_catalogue."
    input_schema = ReportRequest

    def __init__(self, session_factory):
        self.session_factory = session_factory

    async def execute(self, arguments, context):
        async with self.session_factory() as session:
            records = await FinancialQueryService(session).execute(arguments, context.user_id)
        rows = [ReportRow(label=row.label, value=row.value) for row in records]
        return ReportResult(spec=ReportSpec(**arguments.model_dump(include=set(ReportSpec.model_fields))),
            rows=rows, total=sum(row.value for row in rows),
            first_record=min((row.first_record for row in records), default=None),
            last_record=max((row.last_record for row in records), default=None),
            unit=METRICS[arguments.measure].unit)
