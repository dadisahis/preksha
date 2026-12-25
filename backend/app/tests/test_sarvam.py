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
        "synthetic.wav", audio, "audio/wav")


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
