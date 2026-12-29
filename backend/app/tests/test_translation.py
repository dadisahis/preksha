import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

import pytest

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


@pytest.mark.asyncio
async def test_failed_answer_translation_keeps_the_english_answer():
    from app.schemas.conversation import ConversationRequest, ConversationResponse, LanguageExtraction
    from app.tests.test_conversation import service

    application, _, gateway = service([])
    application._extract_language = AsyncMock(return_value=LanguageExtraction(
        language="hi-IN", script_style="native", explicit_language=False))
    english = ConversationResponse(id=uuid4(), status="answered", answer="Recorded spending was INR 50.",
                                   reference_date="2026-12-29", language="en-IN")
    application._answer = AsyncMock(return_value=english)

    async def translate(text, source, target, *, romanized=False):
        if target == "en-IN":
            return "How much did I spend?"
        raise ValueError("Mayura unavailable")

    gateway.translate = translate
    request = ConversationRequest(text="मैंने कितना खर्च किया?", reference_date="2026-12-29")
    response = await application._translated_answer(UUID(int=1), request, None)
    assert response is english
    assert response.language == "en-IN" and response.answer == "Recorded spending was INR 50."
    application._answer.assert_awaited_once()


@pytest.mark.asyncio
async def test_translation_keeps_the_selected_saved_tag():
    from app.schemas.conversation import ConversationRequest, ConversationResponse, LanguageExtraction
    from app.tests.test_conversation import service

    application, _, gateway = service([])
    application._extract_language = AsyncMock(return_value=LanguageExtraction(
        language="hi-IN", script_style="native", explicit_language=False))
    application._user_tags = AsyncMock(return_value=[SimpleNamespace(name="junk-food")])
    english = ConversationResponse(id=uuid4(), status="answered", answer="Recorded spending.",
                                   reference_date="2026-12-29", language="en-IN")
    application._answer = AsyncMock(return_value=english)

    async def translate(text, source, target, *, romanized=False):
        return "How much did I spend?" if target == "en-IN" else "दर्ज खर्च।"

    gateway.translate = translate
    response = await application._translated_answer(UUID(int=1), ConversationRequest(
        text="@junk-food पर कितना खर्च हुआ?", reference_date="2026-12-29"), None)
    assert "@junk-food" in application._answer.await_args.args[1].text
    assert response.language == "hi-IN"
