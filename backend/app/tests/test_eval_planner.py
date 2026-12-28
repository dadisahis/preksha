"""Offline checks for isolated Token Factory trials."""
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.providers.sarvam import SarvamGateway
from scripts.eval_planner import cases, grade


@pytest.mark.asyncio
@pytest.mark.parametrize("model,effort", [("qwen38-27b", "none"), ("glm5.3-flash", "high")])
async def test_only_selected_task_uses_v2(model, effort):
    response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="{}"))])
    chat = SimpleNamespace(completions=AsyncMock(return_value=response),
                           completions_v2=AsyncMock(return_value=response))
    gateway = SarvamGateway(SimpleNamespace(chat=chat), task_models={"planning": model})
    await gateway.complete_json([], {}, task="planning")
    await gateway.complete_json([], {}, task="narration")
    assert chat.completions.await_args.kwargs["model"] == "sarvam-105b"
    params = chat.completions_v2.await_args.kwargs
    assert params["model"] == model
    assert params["reasoning_effort"] == effort
    assert params["request_options"]["max_retries"] == 0


def test_fixed_context_and_grading():
    jobs = list(cases())
    assert len(jobs) == len({job[0] for job in jobs}) == 30
    for name, request, messages, expected in jobs:
        assert not request.follow_up_key
        assert messages[-1]["content"] == request.text
        assert "Application context" in messages[0]["content"]
        if name == "payment-method":
            plan = dict(action="financial_report", dimension="payment_channel")
            assert not grade({"plan":plan}, request, expected)["errors"]
            plan.update(payment_channel="upi", payment_channel_mention="payment method")
            result = grade({"plan":plan}, request, expected)
            assert result["invented"] == ["payment_channel"]
            assert "payment_channel" in result["errors"]


@pytest.mark.asyncio
@pytest.mark.parametrize("override,expected", [
    (None, {"planning": "glm5.3-flash"}),
    ("", {}),
    ("qwen38-27b", {"planning": "qwen38-27b"}),
])
async def test_application_model_routing(monkeypatch, override, expected):
    import main

    monkeypatch.setenv("SARVAM_API_KEY", "offline")
    monkeypatch.delenv("SARVAM_PLANNER_MODEL", raising=False)
    monkeypatch.setattr(main, "dotenv_values", lambda _: {})
    if override is not None:
        monkeypatch.setenv("SARVAM_PLANNER_MODEL", override)
    app = main.FastAPI()
    async with main.lifespan(app):
        gateway = app.state.conversation.gateway
        assert gateway.task_models == expected
        assert gateway.chat_model == "sarvam-105b"
        assert gateway.speech_model == "saaras:v4"
        assert gateway.voice_model == "bulbul:v3"
