"""Async Sarvam adapter. The caller owns the HTTP client lifecycle."""
import base64
import json
from collections.abc import Mapping, Sequence

from sarvamai import AsyncSarvamAI


class SarvamGateway:
    def __init__(
        self, client: AsyncSarvamAI, *, chat_model: str = "sarvam-105b",
        speech_model: str = "saaras:v4", voice_model: str = "bulbul:v3",
    ):
        self.client = client
        self.chat_model = chat_model
        self.speech_model = speech_model
        self.voice_model = voice_model

    async def complete_json(self, messages: Sequence[Mapping], schema: dict) -> dict:
        response = await self.client.chat.completions(
            model=self.chat_model, messages=list(messages), max_tokens=512,
            reasoning_effort="low", temperature=0,
            response_format={
                "type": "json_schema",
                "json_schema": {"name": "financial_intent", "strict": True, "schema": schema},
            },
            request_options={"max_retries": 0},
        )
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Sarvam returned no structured content")
        result = json.loads(content)
        if not isinstance(result, dict):
            raise ValueError("Sarvam structured content must be an object")
        return result

    async def synthesize(self, text: str, language_code: str) -> tuple[bytes, ...]:
        response = await self.client.text_to_speech.convert(
            text=text, language_code=language_code, model=self.voice_model,
            output_audio_codec="wav", request_options={"max_retries": 0},
        )
        if not response.audios:
            raise ValueError("Bulbul returned no audio")
        return tuple(base64.b64decode(audio, validate=True) for audio in response.audios)

    async def transcribe(self, audio: bytes, language_code: str) -> str:
        response = await self.client.speech_to_text.transcribe(
            file=("synthetic.wav", audio, "audio/wav"), model=self.speech_model,
            mode="transcribe", language_code=language_code,
            request_options={"max_retries": 0},
        )
        if not response.transcript or not response.transcript.strip():
            raise ValueError("Saaras returned an empty transcript")
        return response.transcript
