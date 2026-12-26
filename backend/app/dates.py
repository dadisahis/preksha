"""Central calendar policy. Language models select labels; Python owns dates."""
from calendar import monthrange
from datetime import date, datetime, timedelta
from enum import StrEnum
import re
from typing import NamedTuple

from pydantic import BaseModel, ConfigDict, Field, model_validator
from zoneinfo import ZoneInfo

INDIA_TIMEZONE = ZoneInfo("Asia/Kolkata")


def current_date_in_india() -> date:
    return datetime.now(INDIA_TIMEZONE).date()


class DatePeriod(StrEnum):
    TODAY = "today"
    YESTERDAY = "yesterday"
    TOMORROW = "tomorrow"
    THIS_WEEK = "this_week"
    LAST_WEEK = "last_week"
    NEXT_WEEK = "next_week"
    THIS_MONTH = "this_month"
    LAST_MONTH = "last_month"
    NEXT_MONTH = "next_month"
    THIS_QUARTER = "this_quarter"
    LAST_QUARTER = "last_quarter"
    NEXT_QUARTER = "next_quarter"
    THIS_YEAR = "this_year"
    LAST_YEAR = "last_year"
    NEXT_YEAR = "next_year"
    THIS_FINANCIAL_YEAR = "this_financial_year"
    LAST_FINANCIAL_YEAR = "last_financial_year"
    NEXT_FINANCIAL_YEAR = "next_financial_year"
    CALENDAR_MONTH = "calendar_month"
    CALENDAR_QUARTER = "calendar_quarter"
    CALENDAR_YEAR = "calendar_year"
    LAST_N_DAYS = "last_n_days"
    NEXT_N_DAYS = "next_n_days"
    LAST_N_WEEKS = "last_n_weeks"
    NEXT_N_WEEKS = "next_n_weeks"
    LAST_N_MONTHS = "last_n_months"
    NEXT_N_MONTHS = "next_n_months"
    LAST_N_QUARTERS = "last_n_quarters"
    NEXT_N_QUARTERS = "next_n_quarters"
    LAST_N_YEARS = "last_n_years"
    NEXT_N_YEARS = "next_n_years"
    CUSTOM = "custom"


class YearReference(StrEnum):
    EXPLICIT = "explicit"
    THIS_YEAR = "this_year"
    LAST_YEAR = "last_year"
    NEXT_YEAR = "next_year"
    MOST_RECENT = "most_recent"


NAMED_PERIODS = {DatePeriod.CALENDAR_MONTH, DatePeriod.CALENDAR_QUARTER, DatePeriod.CALENDAR_YEAR}
ALIASES = {
    "this_day": "today", "last_day": "yesterday", "previous_day": "yesterday", "next_day": "tomorrow",
    "fytd": "this_financial_year", "financial_year_to_date": "this_financial_year",
    "mtd": "this_month", "month_to_date": "this_month",
    "qtd": "this_quarter", "quarter_to_date": "this_quarter",
    "ytd": "this_year", "year_to_date": "this_year",
    "previous_month": "last_month", "previous_quarter": "last_quarter",
    "previous_year": "last_year", "previous_week": "last_week",
    "this_fiscal_year": "this_financial_year", "last_fiscal_year": "last_financial_year",
    "next_fiscal_year": "next_financial_year",
}


class DateQuery(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    period: DatePeriod
    start_date: date | None = None
    end_date: date | None = None
    month: int | None = Field(default=None, ge=1, le=12, strict=True)
    quarter: int | None = Field(default=None, ge=1, le=4, strict=True)
    year: int | None = Field(default=None, ge=1, le=9999, strict=True)
    year_reference: YearReference | None = None
    count: int | None = Field(default=None, ge=1, le=3660, strict=True)

    @model_validator(mode="before")
    @classmethod
    def normalize_labels_and_parameters(cls, value):
        if not isinstance(value, dict):
            return value
        values = dict(value)
        label = values.get("period")
        if isinstance(label, str):
            label = label.strip().lower().replace("-", "_").replace(" ", "_")
            label = ALIASES.get(label, label)
            match = re.fullmatch(r"(last|past|next)_(\d+)_(days?|weeks?|months?|quarters?|years?)", label)
            if match:
                direction, count, unit = match.groups()
                count = int(count)
                if values.get("count") not in (None, count):
                    raise ValueError("Period label and count disagree")
                values["count"] = count
                label = ("last" if direction == "past" else direction) + "_n_" + unit.rstrip("s") + "s"
            values["period"] = label
        # Incidental model dates never override a selected calendar label.
        if label != DatePeriod.CUSTOM:
            values["start_date"] = values["end_date"] = None
        if label not in NAMED_PERIODS:
            values["month"] = values["quarter"] = values["year"] = values["year_reference"] = None
        else:
            if label != DatePeriod.CALENDAR_MONTH:
                values["month"] = None
            if label != DatePeriod.CALENDAR_QUARTER:
                values["quarter"] = None
            if values.get("year_reference") in (
                YearReference.THIS_YEAR, YearReference.LAST_YEAR, YearReference.NEXT_YEAR,
                YearReference.MOST_RECENT,
            ):
                values["year"] = None
        if not isinstance(label, str) or "_n_" not in label:
            values["count"] = None
        return values

    @model_validator(mode="after")
    def validate_parameters(self):
        if self.period == DatePeriod.CUSTOM:
            if self.start_date is None or self.end_date is None or self.start_date > self.end_date:
                raise ValueError("Custom period requires both dates in chronological order")
        if self.period == DatePeriod.CALENDAR_MONTH and self.month is None:
            raise ValueError("Calendar month requires month")
        if self.period == DatePeriod.CALENDAR_QUARTER and self.quarter is None:
            raise ValueError("Calendar quarter requires quarter")
        if self.period in NAMED_PERIODS and self.year_reference == YearReference.EXPLICIT and self.year is None:
            raise ValueError("Explicit year requires year")
        if "_n_" in self.period and self.count is None:
            raise ValueError("Multi-period label requires count")
        return self


class DateRange(NamedTuple):
    start_date: date
    end_date: date


def _month_start(value: date, offset: int = 0) -> date:
    year, month = divmod(value.year * 12 + value.month - 1 + offset, 12)
    return date(year, month + 1, 1)


def _named_year(query: DateQuery, reference: date, start_month: int) -> int:
    mode = query.year_reference
    if mode == YearReference.THIS_YEAR:
        return reference.year
    if mode == YearReference.LAST_YEAR:
        return reference.year - 1
    if mode == YearReference.NEXT_YEAR:
        return reference.year + 1
    if query.year is not None:
        return query.year
    # An unqualified named period means its most recent start, including this period.
    return reference.year - (start_month > reference.month)


def resolve_period(query: DateQuery, reference_date: date | None = None) -> DateRange:
    """Inclusive bounds. Current periods are to-date; prior/next periods are complete."""
    reference = reference_date if reference_date is not None else current_date_in_india()
    period = query.period
    try:
        if period == DatePeriod.CUSTOM:
            return DateRange(query.start_date, query.end_date)
        if period in (DatePeriod.TODAY, DatePeriod.YESTERDAY, DatePeriod.TOMORROW):
            offset = {DatePeriod.TODAY: 0, DatePeriod.YESTERDAY: -1, DatePeriod.TOMORROW: 1}[period]
            day = reference + timedelta(days=offset)
            return DateRange(day, day)
        if period in NAMED_PERIODS:
            month = query.month if period == DatePeriod.CALENDAR_MONTH else (
                (query.quarter - 1) * 3 + 1 if period == DatePeriod.CALENDAR_QUARTER else 1)
            year = _named_year(query, reference, month)
            start = date(year, month, 1)
            span = {DatePeriod.CALENDAR_MONTH: 1, DatePeriod.CALENDAR_QUARTER: 3,
                    DatePeriod.CALENDAR_YEAR: 12}[period]
            final_month = _month_start(start, span - 1)
            return DateRange(start, final_month.replace(day=monthrange(final_month.year, final_month.month)[1]))
        if period in (DatePeriod.LAST_N_DAYS, DatePeriod.NEXT_N_DAYS):
            if period == DatePeriod.LAST_N_DAYS:
                return DateRange(reference - timedelta(days=query.count - 1), reference)
            return DateRange(reference + timedelta(days=1), reference + timedelta(days=query.count))

        direction, unit = period.split("_", 1)
        count = query.count if unit.startswith("n_") else 1
        unit = unit.removeprefix("n_").removesuffix("s")
        if unit == "week":
            current_start = reference - timedelta(days=reference.weekday())
            if direction == "this":
                return DateRange(current_start, reference)
            if direction == "last":
                return DateRange(current_start - timedelta(weeks=count), current_start - timedelta(days=1))
            return DateRange(current_start + timedelta(weeks=1), current_start + timedelta(weeks=count + 1, days=-1))
        if unit == "month":
            current_start, span = reference.replace(day=1), 1
        elif unit == "quarter":
            current_start, span = reference.replace(month=((reference.month - 1) // 3) * 3 + 1, day=1), 3
        elif unit == "year":
            current_start, span = reference.replace(month=1, day=1), 12
        elif unit == "financial_year":
            current_start, span = date(reference.year - (reference.month < 4), 4, 1), 12
        else:
            raise ValueError("Unsupported calendar unit")
        if direction == "this":
            return DateRange(current_start, reference)
        if direction == "last":
            return DateRange(_month_start(current_start, -span * count), current_start - timedelta(days=1))
        start = _month_start(current_start, span)
        final_month = _month_start(start, span * count - 1)
        return DateRange(start, final_month.replace(day=monthrange(final_month.year, final_month.month)[1]))
    except (OverflowError, ValueError) as error:
        raise ValueError("Period falls outside the supported calendar") from error
