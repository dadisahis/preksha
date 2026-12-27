import base64
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.providers.sarvam import SarvamGateway


def fake_client():
    return SimpleNamespace(
        chat=SimpleNamespace(completions=AsyncMock()),
        text_to_speech=SimpleNamespace(convert=AsyncMock()),
        speech_to_text=SimpleNamespace(transcribe=AsyncMock()),
    )


@pytest.mark.asyncio
async def test_structured_chat_uses_configured_model():
    client = fake_client()
    client.chat.completions.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content='{"delay_days":7}'))])
    gateway = SarvamGateway(client, chat_model="test-model")
    assert await gateway.complete_json([], {"type": "object"}) == {"delay_days": 7}
    assert client.chat.completions.call_args.kwargs["model"] == "test-model"


@pytest.mark.asyncio
async def test_rejects_empty_chat_content():
    client = fake_client()
    client.chat.completions.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=None))])
    with pytest.raises(ValueError, match="no structured content"):
        await SarvamGateway(client).complete_json([], {})


@pytest.mark.asyncio
async def test_speech_adapter_decodes_audio_and_uploads_bytes():
    client = fake_client()
    audio = b"synthetic fixture bytes"
    client.text_to_speech.convert.return_value = SimpleNamespace(
        audios=[base64.b64encode(audio).decode()])
    client.speech_to_text.transcribe.return_value = SimpleNamespace(transcript="seven days")
    gateway = SarvamGateway(client)
    assert await gateway.synthesize("synthetic", "en-IN") == (audio,)
    assert await gateway.transcribe(audio, "en-IN") == "seven days"
    assert client.speech_to_text.transcribe.call_args.kwargs["file"] == (
        "speech.wav", audio, "audio/wav")


@pytest.mark.asyncio
async def test_provider_errors_propagate():
    client = fake_client()
    client.chat.completions.side_effect = TimeoutError("simulated timeout")
    with pytest.raises(TimeoutError):
        await SarvamGateway(client).complete_json([], {})


@pytest.mark.asyncio
async def test_lifespan_owns_engine_and_http_client(monkeypatch):
    import main

    engine = SimpleNamespace(dispose=AsyncMock())
    monkeypatch.setattr(main, "database_url", lambda: "unused-url")
    monkeypatch.setattr(main, "create_async_engine", lambda *args, **kwargs: engine)
    async with main.lifespan(main.app):
        assert main.app.state.session_factory is not None
        engine.dispose.assert_not_awaited()
    engine.dispose.assert_awaited_once()

@pytest.mark.asyncio
async def test_structured_output_names_distinguish_planning_and_narration():
    client = fake_client()
    client.chat.completions.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content='{"value":true}'))])
    gateway = SarvamGateway(client)
    await gateway.complete_json([], {"title": "SpendingPlan", "type": "object"})
    await gateway.complete_json([], {"title": "Narration", "type": "object"})
    names = [call.kwargs["response_format"]["json_schema"]["name"]
             for call in client.chat.completions.call_args_list]
    assert names[0].startswith("SpendingPlan_")
    assert names[1].startswith("Narration_")


@pytest.mark.asyncio
@pytest.mark.parametrize("content", ['{"language":', '[]'])
async def test_rejects_malformed_or_non_object_structured_content(content):
    from app.providers.sarvam import StructuredResponseError

    client = fake_client()
    client.chat.completions.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))])
    with pytest.raises(StructuredResponseError):
        await SarvamGateway(client).complete_json([], {})


def test_strict_schema_requires_nullable_fields_without_mutating_contract():
    from app.providers.sarvam import strict_schema
    from app.schemas.conversation import ConversationPlan

    original = ConversationPlan.model_json_schema()
    strict = strict_schema(original)
    decision = strict["$defs"]["PlanningDecision"]
    assert set(decision["required"]) == set(decision["properties"])
    assert "default" not in decision["properties"]["kind"]
    assert original["$defs"]["PlanningDecision"]["properties"]["kind"]["default"] is None


@pytest.mark.asyncio
async def test_schema_name_changes_with_contract_and_is_stable_for_identical_contract():
    client = fake_client()
    client.chat.completions.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content='{}'))])
    gateway = SarvamGateway(client)
    schema = {"title": "Plan", "type": "object", "properties": {"answer": {"type": "string"}}}
    await gateway.complete_json([], schema)
    await gateway.complete_json([], schema)
    await gateway.complete_json([], {**schema, "properties": {"action": {"type": "string"}}})
    names = [call.kwargs["response_format"]["json_schema"]["name"]
             for call in client.chat.completions.call_args_list]
    assert names[0] == names[1]
    assert names[0] != names[2]


@pytest.mark.asyncio
async def test_truncated_output_is_rejected_even_if_it_looks_like_json():
    from app.providers.sarvam import StructuredResponseError

    client = fake_client()
    client.chat.completions.return_value = SimpleNamespace(choices=[
        SimpleNamespace(finish_reason="length", message=SimpleNamespace(content='{}'))])
    with pytest.raises(StructuredResponseError, match="truncated"):
        await SarvamGateway(client).complete_json([], {})


@pytest.mark.asyncio
@pytest.mark.parametrize("task,effort,limit", [
    ("extraction", "medium", 3072),
    ("planning", "high", 8192),
    ("narration", "medium", 4096),
    ("interpreter", "low", 2048),
])
async def test_inference_budget_follows_task_not_schema(task, effort, limit):
    client = fake_client()
    client.chat.completions.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="{}"))])
    await SarvamGateway(client).complete_json([], {"title": "InterpreterReply"}, task=task)
    params = client.chat.completions.await_args.kwargs
    assert (params["reasoning_effort"], params["max_tokens"]) == (effort, limit)
    assert params["temperature"] == 0
    assert params["response_format"]["json_schema"]["strict"]
    assert params["request_options"]["max_retries"] == 0
