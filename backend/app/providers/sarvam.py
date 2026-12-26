"""Async Sarvam adapter. The caller owns the HTTP client lifecycle."""
import base64
import json
from hashlib import sha256
from collections.abc import Mapping, Sequence

from sarvamai import AsyncSarvamAI


def strict_schema(value):
    """Require nullable fields too, as expected by strict structured output."""
    if isinstance(value, list):
        return [strict_schema(item) for item in value]
    if not isinstance(value, dict):
        return value
    result = {key: strict_schema(item) for key, item in value.items() if key != "default"}
    if "properties" in result:
        result["required"] = list(result["properties"])
    return result


class StructuredResponseError(ValueError):
    """The provider did not return a complete structured object."""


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
        output_schema = strict_schema(schema)
        schema_digest = sha256(json.dumps(output_schema, sort_keys=True).encode()).hexdigest()[:8]
        schema_name = schema.get("title", "response")[:48] + "_" + schema_digest
        response = await self.client.chat.completions(
            model=self.chat_model, messages=list(messages), max_tokens=1024,
            reasoning_effort="low", temperature=0,
            response_format={
                "type": "json_schema",
                "json_schema": {"name": schema_name, "strict": True, "schema": output_schema},
            },
            request_options={"max_retries": 0},
        )
        if not response.choices:
            raise StructuredResponseError("Sarvam returned no choices")
        if getattr(response.choices[0], "finish_reason", None) == "length":
            raise StructuredResponseError("Sarvam structured content was truncated")
        content = response.choices[0].message.content
        if not content:
            raise StructuredResponseError("Sarvam returned no structured content")
        try:
            result = json.loads(content)
        except json.JSONDecodeError as error:
            raise StructuredResponseError("Sarvam returned malformed structured content") from error
        if not isinstance(result, dict):
            raise StructuredResponseError("Sarvam structured content must be an object")
        return result

    async def synthesize(self, text: str, language_code: str) -> tuple[bytes, ...]:
        response = await self.client.text_to_speech.convert(
            text=text, language_code=language_code, model=self.voice_model,
            output_audio_codec="wav", request_options={"max_retries": 0},
        )
        if not response.audios:
            raise ValueError("Bulbul returned no audio")
        return tuple(base64.b64decode(audio, validate=True) for audio in response.audios)

    async def transcribe(self, audio: bytes, language_code: str, *,
                         filename: str = "speech.wav", content_type: str = "audio/wav",
                         script_style: str = "native") -> str:
        response = await self.client.speech_to_text.transcribe(
            file=(filename, audio, content_type), model=self.speech_model,
            mode="translit" if script_style == "romanized" else "transcribe", language_code=language_code,
            request_options={"max_retries": 0},
        )
        if not response.transcript or not response.transcript.strip():
            raise ValueError("Saaras returned an empty transcript")
        return response.transcript
