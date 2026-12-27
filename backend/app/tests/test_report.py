from uuid import UUID

import pytest
from pydantic import ValidationError
from sqlalchemy import select

from app.tools.report import ReportRequest, compile_report, validate_report_sql


def test_report_sql_checks_query_shape_and_user_bindings():
    spec = ReportRequest(dimension="category", start_date="2026-03-01", end_date="2026-03-31")
    user = UUID(int=1)
    query = compile_report(spec, user)
    validate_report_sql(query, spec, user)
    for changed in [compile_report(spec, UUID(int=2)), select(1), query.limit(1)]:
        with pytest.raises(ValueError):
            validate_report_sql(changed, spec, user)


@pytest.mark.parametrize("options", [{"dimension":"other"}, {"dimension":"category","sql":"SELECT 1"},
                                     {"dimension":"month","measure":"unsupported"}])
def test_report_rejects_outside_catalogue(options):
    with pytest.raises(ValidationError):
        ReportRequest(**options)


def test_financial_catalogue_matches_schema_and_compiler():
    from typing import get_args
    from app.services.financial_query import Dimension, Measure, query_catalogue

    catalogue = query_catalogue()
    assert set(get_args(Measure)) == set(catalogue["measures"])
    assert set(get_args(Dimension)) == set(catalogue["dimensions"])
    assert catalogue["columns"]["ledger_entries.amount_paise"]["role"] == "measure"
    assert catalogue["columns"]["accounts.user_id"]["role"] == "scope"
    assert "ledger_entries.transaction_reference" not in catalogue["columns"]


@pytest.mark.parametrize("options", [
    {"dimension":"total", "measure":"income", "category":"groceries"},
    {"dimension":"category", "measure":"savings"},
    {"dimension":"account", "account_kind":"fake"},
    {"dimension":"day", "payment_channel":"unrecognized"},
    {"dimension":"day", "user_id":str(UUID(int=2))},
])
def test_invalid_financial_combinations(options):
    with pytest.raises(ValidationError):
        ReportRequest(**options)
