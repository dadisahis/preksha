from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx
import pytest

from main import app


@pytest.mark.asyncio
async def test_audio_delivers_webm_with_auto_language_and_romanized_output(monkeypatch):
    provider = SimpleNamespace(transcribe=AsyncMock(return_value="mere kharche"))
    monkeypatch.setattr(app.state, "sarvam", provider, raising=False)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        result = await client.post("/api/transcriptions?script_style=romanized",
                                   content=b"webm test", headers={"Content-Type":"audio/webm;codecs=opus"})
    assert result.status_code == 200
    assert result.json()["text"] == "mere kharche"
    provider.transcribe.assert_awaited_once_with(b"webm test", "unknown",
        filename="question.webm", content_type="audio/webm", script_style="romanized")


@pytest.mark.asyncio
@pytest.mark.parametrize("body,mime,status", [
    (b"", "audio/wav", 422),
    (b"data", "text/plain", 415),
    (b"x" * (5*1024*1024+1), "audio/webm", 413),
])
async def test_invalid_upload_does_not_reach_provider(monkeypatch, body, mime, status):
    provider = SimpleNamespace(transcribe=AsyncMock())
    monkeypatch.setattr(app.state, "sarvam", provider, raising=False)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/transcriptions", content=body, headers={"Content-Type":mime})
    assert response.status_code == status
    provider.transcribe.assert_not_awaited()


@pytest.mark.asyncio
async def test_timeout_and_empty_transcript_are_actionable(monkeypatch):
    provider = SimpleNamespace(transcribe=AsyncMock())
    monkeypatch.setattr(app.state, "sarvam", provider, raising=False)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        provider.transcribe.side_effect = TimeoutError()
        assert (await client.post("/api/transcriptions", content=b"wav",
                headers={"Content-Type":"audio/wav"})).status_code == 504
        provider.transcribe.side_effect = None
        provider.transcribe.return_value = " "
        assert (await client.post("/api/transcriptions", content=b"wav",
                headers={"Content-Type":"audio/wav"})).status_code == 422
