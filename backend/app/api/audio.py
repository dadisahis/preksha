"""Bounded audio upload for editable Saaras transcription."""
from typing import Literal

import httpx
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from sarvamai.core import ApiError

from app.schemas.conversation import Language

router = APIRouter(tags=["Audio"])
MAX_AUDIO_BYTES = 5 * 1024 * 1024
FORMATS = {"audio/webm": "webm", "audio/ogg": "ogg", "audio/mp4": "mp4",
           "audio/wav": "wav", "audio/x-wav": "wav"}


class Transcript(BaseModel):
    text: str


@router.post("/transcriptions", response_model=Transcript)
async def transcribe(request: Request, language: Language | Literal["unknown"] = "unknown",
                     script_style: Literal["native", "romanized"] = "native"):
    gateway = request.app.state.sarvam
    if gateway is None:
        raise HTTPException(503, "Speech input is not configured.")
    content_type = request.headers.get("content-type", "").split(";")[0].lower()
    if content_type not in FORMATS:
        raise HTTPException(415, "Use WebM, Ogg, MP4 or WAV audio.")
    audio = bytearray()
    async for chunk in request.stream():
        if len(audio) + len(chunk) > MAX_AUDIO_BYTES:
            raise HTTPException(413, "Recording is too large. Please use a shorter question.")
        audio.extend(chunk)
    if not audio:
        raise HTTPException(422, "The recording is empty.")
    try:
        transcript = await gateway.transcribe(bytes(audio), language,
            filename="question." + FORMATS[content_type], content_type=content_type,
            script_style=script_style)
    except (httpx.TimeoutException, TimeoutError) as error:
        raise HTTPException(504, "Transcription timed out. Please record again.") from error
    except (ApiError, httpx.HTTPError) as error:
        raise HTTPException(502, "Speech recognition is unavailable. Please try again.") from error
    except ValueError as error:
        raise HTTPException(422, "No speech was recognized. Please record again.") from error
    if not transcript.strip():
        raise HTTPException(422, "No speech was recognized. Please record again.")
    if len(transcript) > 2000:
        raise HTTPException(422, "Please record a shorter question.")
    return Transcript(text=transcript.strip())
