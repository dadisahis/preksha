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
