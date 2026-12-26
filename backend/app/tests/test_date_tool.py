"""Date-tool validation and trusted clock context."""
from datetime import date
from uuid import UUID

import pytest
from pydantic import ValidationError

from app.tools.dates import ResolveDateRangeTool
from app.tools.registry import ToolContext, ToolRegistry


@pytest.mark.asyncio
async def test_date_tool_uses_context_year_and_returns_inclusive_dates():
    registry = ToolRegistry([ResolveDateRangeTool()])
    result = await registry.execute(
        "resolve_date_range",
        {"period": "calendar_month", "month": 4, "year_reference": "this_year", "year": 2025},
        ToolContext(UUID(int=1), reference_date=date(2026, 12, 26)),
    )
    assert result.reference_date == date(2026, 12, 26)
    assert result.start_date == date(2026, 4, 1)
    assert result.end_date == date(2026, 4, 30)
    assert result.timezone == "Asia/Kolkata"


@pytest.mark.asyncio
@pytest.mark.parametrize("extra", [
    {"reference_date": "2025-01-01"},
    {"user_id": str(UUID(int=2))},
])
async def test_model_cannot_override_date_tool_context(extra):
    registry = ToolRegistry([ResolveDateRangeTool()])
    with pytest.raises(ValidationError):
        await registry.execute(
            "resolve_date_range", {"period": "this_year", **extra},
            ToolContext(UUID(int=1), reference_date=date(2026, 12, 26)),
        )


@pytest.mark.asyncio
async def test_date_tool_requires_complete_custom_dates():
    registry = ToolRegistry([ResolveDateRangeTool()])
    with pytest.raises(ValidationError):
        await registry.execute(
            "resolve_date_range", {"period": "custom", "start_date": "2026-04-01"},
            ToolContext(UUID(int=1)),
        )


def test_registry_advertises_date_tool():
    catalogue = ToolRegistry([ResolveDateRangeTool()]).catalogue()
    assert catalogue[0]["name"] == "resolve_date_range"
    assert "reference date" in catalogue[0]["description"]
