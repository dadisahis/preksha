"""Calendar boundaries and labels independent of AI, database and system time."""
from datetime import date, datetime, timezone

import pytest
from pydantic import ValidationError

from app.dates import DatePeriod, DateQuery, current_date_in_india, resolve_period

REFERENCE = date(2026, 5, 15)


@pytest.mark.parametrize("period,start,end", [
    ("today", "2026-05-15", "2026-05-15"),
    ("yesterday", "2026-05-14", "2026-05-14"),
    ("tomorrow", "2026-05-16", "2026-05-16"),
    ("this week", "2026-05-11", "2026-05-15"),
    ("last week", "2026-05-04", "2026-05-10"),
    ("next week", "2026-05-18", "2026-05-24"),
    ("this month", "2026-05-01", "2026-05-15"),
    ("last month", "2026-04-01", "2026-04-30"),
    ("next month", "2026-06-01", "2026-06-30"),
    ("this quarter", "2026-04-01", "2026-05-15"),
    ("last quarter", "2026-01-01", "2026-03-31"),
    ("next quarter", "2026-07-01", "2026-09-30"),
    ("this year", "2026-01-01", "2026-05-15"),
    ("last year", "2025-01-01", "2025-12-31"),
    ("next year", "2027-01-01", "2027-12-31"),
    ("this financial year", "2026-04-01", "2026-05-15"),
    ("last financial year", "2025-04-01", "2026-03-31"),
    ("next financial year", "2027-04-01", "2028-03-31"),
    ("last 7 days", "2026-05-09", "2026-05-15"),
    ("next 7 days", "2026-05-16", "2026-05-22"),
    ("last 2 weeks", "2026-04-27", "2026-05-10"),
    ("next 2 weeks", "2026-05-18", "2026-05-31"),
    ("last 3 months", "2026-02-01", "2026-04-30"),
    ("next 3 months", "2026-06-01", "2026-08-31"),
    ("last 2 quarters", "2025-10-01", "2026-03-31"),
    ("next 2 quarters", "2026-07-01", "2026-12-31"),
    ("last 2 years", "2024-01-01", "2025-12-31"),
    ("next 2 years", "2027-01-01", "2028-12-31"),
])
def test_inclusive_period_boundaries(period, start, end):
    result = resolve_period(DateQuery(period=period), REFERENCE)
    assert result.start_date == date.fromisoformat(start)
    assert result.end_date == date.fromisoformat(end)


@pytest.mark.parametrize("period,params", [
    (period, {"month": 4} if period == "calendar_month" else
             {"quarter": 2} if period == "calendar_quarter" else
             {"start_date": "2026-01-01", "end_date": "2026-03-31"} if period == "custom" else
             {"count": 2} if "_n_" in period else {})
    for period in DatePeriod
])
def test_every_advertised_period_resolves(period, params):
    result = resolve_period(DateQuery(period=period, **params), REFERENCE)
    assert result.start_date <= result.end_date


@pytest.mark.parametrize("mode,year,expected", [
    ("this_year", 2025, 2026),
    ("last_year", 2026, 2025),
    ("next_year", 2025, 2027),
    ("explicit", 2025, 2025),
    ("most_recent", None, 2025),
    (None, 2024, 2024),
    (None, None, 2025),
])
def test_named_month_year_labels_override_model_year_guesses(mode, year, expected):
    query = DateQuery(period="calendar_month", month=4, year_reference=mode, year=year)
    result = resolve_period(query, date(2026, 2, 10))
    assert result == (date(expected, 4, 1), date(expected, 4, 30))


@pytest.mark.parametrize("month", [3, 4])
def test_march_and_april_this_year_are_2026(month):
    query = DateQuery(period="calendar_month", month=month, year_reference="this_year", year=2025)
    result = resolve_period(query, date(2026, 12, 26))
    assert result.start_date == date(2026, month, 1)
    assert result.end_date.year == 2026


@pytest.mark.parametrize("period,reference,start,end", [
    ("last month", "2026-01-01", "2025-12-01", "2025-12-31"),
    ("last quarter", "2026-01-01", "2025-10-01", "2025-12-31"),
    ("next quarter", "2026-12-31", "2027-01-01", "2027-03-31"),
    ("last month", "2024-03-01", "2024-02-01", "2024-02-29"),
    ("last month", "2100-03-01", "2100-02-01", "2100-02-28"),
    ("this financial year", "2026-03-31", "2025-04-01", "2026-03-31"),
    ("this financial year", "2026-04-01", "2026-04-01", "2026-04-01"),
    ("last financial year", "2026-04-01", "2025-04-01", "2026-03-31"),
    ("this week", "2026-01-01", "2025-12-29", "2026-01-01"),
])
def test_year_quarter_leap_and_financial_year_edges(period, reference, start, end):
    assert resolve_period(DateQuery(period=period), date.fromisoformat(reference)) == (
        date.fromisoformat(start), date.fromisoformat(end))


@pytest.mark.parametrize("label,canonical", [
    ("YTD", "this_year"), ("month-to-date", "this_month"),
    ("QTD", "this_quarter"), ("previous quarter", "last_quarter"),
    ("this fiscal year", "this_financial_year"), ("past 30 days", "last_n_days"),
])
def test_aliases_share_the_same_policy(label, canonical):
    assert DateQuery(period=label).period == canonical


@pytest.mark.parametrize("values", [
    {"period": "calendar_month"},
    {"period": "calendar_quarter", "quarter": 5},
    {"period": "calendar_year", "year_reference": "explicit"},
    {"period": "last_n_days"},
    {"period": "last_n_days", "count": 0},
    {"period": "last_n_days", "count": True},
    {"period": "last 7 days", "count": 8},
    {"period": "custom", "start_date": "2026-03-01", "end_date": "2026-02-01"},
    {"period": "custom", "start_date": "2026-01-01"},
    {"period": "unsupported"},
])
def test_invalid_date_inputs_are_rejected(values):
    with pytest.raises(ValidationError):
        DateQuery(**values)


def test_named_quarter_full_year_and_custom_dates():
    assert resolve_period(DateQuery(period="calendar_quarter", quarter=1,
        year_reference="last_year"), REFERENCE) == (date(2025, 1, 1), date(2025, 3, 31))
    assert resolve_period(DateQuery(period="calendar_year", year=2024,
        year_reference="explicit"), REFERENCE) == (date(2024, 1, 1), date(2024, 12, 31))
    assert resolve_period(DateQuery(period="custom", start_date="2026-02-05",
        end_date="2026-03-02"), REFERENCE) == (date(2026, 2, 5), date(2026, 3, 2))


def test_relative_label_ignores_incidental_model_dates_and_year():
    query = DateQuery(period="this_year", year=2025, start_date="2025-01-01",
                      end_date="2025-12-31")
    assert resolve_period(query, REFERENCE) == (date(2026, 1, 1), REFERENCE)


def test_india_clock_at_utc_day_boundary(monkeypatch):
    import app.dates as dates

    class Clock:
        @staticmethod
        def now(tz):
            return datetime(2026, 12, 31, 20, tzinfo=timezone.utc).astimezone(tz)

    monkeypatch.setattr(dates, "datetime", Clock)
    assert current_date_in_india() == date(2027, 1, 1)
    assert resolve_period(DateQuery(period="this_year")) == (date(2027, 1, 1), date(2027, 1, 1))


def test_calendar_overflow_is_a_clear_validation_failure():
    with pytest.raises(ValueError, match="supported calendar"):
        resolve_period(DateQuery(period="last_year"), date(1, 1, 1))
