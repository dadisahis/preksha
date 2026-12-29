import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from app.services.translation import chunks, from_english, numbers


def run(translated, text="You spent INR 1,550.00."):
    gateway = SimpleNamespace(translate=AsyncMock(return_value=translated))
    return asyncio.run(from_english(gateway, text, "hi-IN", "native"))


def test_keeps_translation_with_same_figures():
    assert run("आपने ₹1550 खर्च किए।") == "आपने ₹1550 खर्च किए।"
    assert numbers("₹१,५५०") == numbers("INR 1,550.00")


def test_rejects_changed_or_missing_figures():
    assert run("आपने ₹1505 खर्च किए।") is None
    assert run("आपने खर्च किया।") is None


def test_long_text_is_split_within_limit():
    assert all(len(part) <= 1000 for part in chunks("A sentence here. " * 200))


def test_hindi_question_runs_in_english_and_returns_hindi():
    from uuid import UUID

    from app.schemas.conversation import ConversationRequest
    from app.tests.test_conversation import PLAN, TEMPLATE, service

    application, _, gateway = service([
        {"language": "hi-IN", "script_style": "native", "plan": PLAN},
        {"template": TEMPLATE},
    ])

    async def translate(text, source, target, *, romanized=False):
        # Echo the figures back, as a faithful translation would.
        return "Groceries last month" if target == "en-IN" else "उत्तर: " + text

    gateway.translate = translate
    result = asyncio.run(application.answer(
        UUID(int=1), ConversationRequest(text="पिछले महीने का किराना खर्च")))

    assert result.language == "hi-IN"
    assert result.answer.startswith("उत्तर: ")
    assert result.narration_status == "generated"
    narration_prompt = gateway.complete_json.await_args_list[-1].args[0][0]["content"]
    assert '"language": "en-IN"' in narration_prompt.replace("'", '"')
