"""Async Sarvam adapter. The caller owns the HTTP client lifecycle."""
import base64
import json
import logging
from dataclasses import dataclass
from hashlib import sha256
from typing import Literal
from collections.abc import Mapping, Sequence

from sarvamai import AsyncSarvamAI
from sarvamai.core import ApiError


InferenceTask = Literal["extraction", "language_extraction", "date_extraction", "planning", "narration", "interpreter"]


@dataclass(frozen=True)
class InferenceSettings:
    reasoning_effort: Literal["low", "medium", "high"]
    max_tokens: int


# Reasoning and visible JSON share a single completion budget.
INFERENCE_SETTINGS: dict[InferenceTask, InferenceSettings] = {
    "extraction": InferenceSettings("medium", 3072),
    "language_extraction": InferenceSettings("low", 1024),
    "date_extraction": InferenceSettings("low", 3072),
    "planning": InferenceSettings("high", 8192),
    "narration": InferenceSettings("medium", 4096),
    "interpreter": InferenceSettings("low", 2048),
}


def strict_schema(value):
    """Require nullable fields too, as expected by strict structured output."""
    if isinstance(value, list):
        return [strict_schema(item) for item in value]
    if not isinstance(value, dict):
        return value
    result = {key: strict_schema(item) for key, item in value.items() if key != "default"}
    if "properties" in result:
        result["required"] = list(result["properties"])
        result.setdefault("additionalProperties", False)
    return result


class StructuredResponseError(ValueError):
    """The provider did not return a complete structured object."""


class SarvamGateway:
    def __init__(
        self, client: AsyncSarvamAI, *, chat_model: str = "sarvam-105b",
        task_models: Mapping[InferenceTask, str] | None = None,
        speech_model: str = "saaras:v4", voice_model: str = "bulbul:v3",
    ):
        self.client = client
        self.chat_model = chat_model
        self.task_models = dict(task_models or {})
        self.speech_model = speech_model
        self.voice_model = voice_model

    def effort_for(self, task: InferenceTask) -> str:
        # Qwen needs thinking off to return structured output in message.content.
        model = self.task_models.get(task, self.chat_model)
        return "none" if model == "qwen38-27b" else INFERENCE_SETTINGS[task].reasoning_effort

    async def complete_json(
        self, messages: Sequence[Mapping], schema: dict, *, task: InferenceTask = "extraction",
    ) -> dict:
        settings = INFERENCE_SETTINGS[task]
        output_schema = strict_schema(schema)
        schema_digest = sha256(json.dumps(output_schema, sort_keys=True).encode()).hexdigest()[:8]
        schema_name = schema.get("title", "response")[:48] + "_" + schema_digest
        # Only explicitly configured tasks opt into Token Factory V2.
        model = self.task_models.get(task, self.chat_model)
        complete = self.client.chat.completions_v2 if task in self.task_models else self.client.chat.completions
        try:
            response = await complete(
                model=model, messages=list(messages), max_tokens=settings.max_tokens,
                reasoning_effort=self.effort_for(task), temperature=0,
                response_format={
                    "type": "json_schema",
                    "json_schema": {"name": schema_name, "strict": True, "schema": output_schema},
                },
                request_options={"max_retries": 0},
            )
        except ApiError as error:
            error.preksha_stage = task
            logging.getLogger(__name__).warning("Provider request failed stage=%s model=%s schema=%s status=%s",
                                                 task, model, schema_name, error.status_code)
            raise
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

    async def translate(self, text: str, source: str, target: str, *, romanized: bool = False) -> str:
        options = {"output_script": "roman"} if romanized else {}
        response = await self.client.text.translate(
            input=text, source_language_code=source, target_language_code=target,
            model="mayura:v1", numerals_format="international",
            request_options={"max_retries": 0}, **options,
        )
        if not response.translated_text:
            raise StructuredResponseError("Sarvam returned no translation")
        return response.translated_text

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
