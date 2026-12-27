"""Check the prompts actually sent to the provider without live inference."""
import json
from typing import get_args

import pytest

from app.prompts import date_clarification, interpretation_repair_prompt, planning_prompt
from app.schemas.conversation import Language


def test_planning_steps_and_context():
    context = {"previous_filters": {"category": "groceries"}}
    instructions, payload = planning_prompt(context).split("## Application context\n")
    assert json.loads(payload)["previous_filters"] == context["previous_filters"]
    steps = [line.split(":")[0] for line in instructions.splitlines() if line.startswith("## Step ")]
    assert steps == [f"## Step {number}" for number in range(1, 9)]
    assert "boolean reuse_scope" in instructions
    assert "monthly_totals" not in instructions
    assert "dimension=month" in instructions
    assert "highest_month" in instructions


@pytest.mark.parametrize("stage, rule", [
    ("extraction", "requires_date_clarification"),
    ("planning", "reuse_scope"),
    ("interpreter", "{result}"),
])
def test_repair_is_scoped_to_failed_stage(stage, rule):
    issues = [{"type": "missing"}]
    prompt = interpretation_repair_prompt(stage, issues)
    assert rule in prompt
    assert not any(other in prompt for other in {"requires_date_clarification", "reuse_scope", "{result}"} - {rule})
    assert json.loads(prompt.split("## Validation issues\n")[1]) == issues


def test_date_clarification_covers_supported_languages():
    for language in get_args(Language):
        assert date_clarification(language, "native").endswith("?")
    assert date_clarification("hi-IN", "romanized").isascii()
