from datetime import date
from types import SimpleNamespace as N

from app.services.insights import report_insights


def test_monthly_report_names_category_and_skips_partial_month():
    rows = [N(label="2026-10", value=300000), N(label="2026-11", value=100000),
            N(label="2026-12", value=5000)]
    summary, highlights = report_insights(
        N(rows=rows, total=405000, unit="paise"), measure="net_spending", dimension="month",
        category="food_delivery", start=date(2026, 1, 1), end=date(2026, 12, 29))

    assert summary == ("Your recorded food delivery net spending totalled ₹4,050 "
                       "from 1 Jan 2026 to 29 Dec 2026.")
    assert highlights == ["Highest: Oct 2026 at ₹3,000.", "Lowest: Dec 2026 at ₹50.",
                          "Nov 2026 was down ₹2,000 from Oct 2026."]
    assert "category" not in " ".join(highlights)
