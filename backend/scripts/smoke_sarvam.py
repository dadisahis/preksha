"""Explicit live smoke test. Uses paid API calls and synthetic content only."""
import asyncio
import os
import argparse
from pathlib import Path

import httpx
from dotenv import dotenv_values
from pydantic import BaseModel, ConfigDict, Field
from sarvamai import AsyncSarvamAI

from app.providers.sarvam import SarvamGateway
from db import event_loop


class DelayIntent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    delay_days: int = Field(strict=True, ge=0)


async def main(*, chat_only: bool = False):
    local = dotenv_values(Path(__file__).resolve().parents[2] / ".env")
    key = os.getenv("SARVAM_API_KEY") or local.get("SARVAM_API_KEY")
    if not key:
        raise RuntimeError("Set SARVAM_API_KEY before running the live smoke test")
    async with httpx.AsyncClient(timeout=45) as http_client:
        gateway = SarvamGateway(AsyncSarvamAI(api_subscription_key=key, httpx_client=http_client))
        failures = []
        try:
            result = await gateway.complete_json(
                [{"role": "system", "content": "Extract the payment delay in days. Return only the requested JSON."},
                 {"role": "user", "content": "Mera customer payment saat din late karega."}],
                DelayIntent.model_json_schema(),
            )
            intent = DelayIntent.model_validate(result)
            assert intent.delay_days == 7
            print("PASS sarvam-105b structured extraction: delay_days=7")
        except Exception as error:
            failures.append("chat")
            print("FAIL chat:", type(error).__name__, "status", getattr(error, "status_code", None))
        if chat_only:
            if failures:
                raise SystemExit('Chat check failed')
            return
        try:
            # Synthetic Hindi. No audio or transcript is written to disk.
            text = "\u092e\u0947\u0930\u093e \u092d\u0941\u0917\u0924\u093e\u0928 \u0938\u093e\u0924 \u0926\u093f\u0928 \u0926\u0947\u0930 \u0938\u0947 \u0906\u090f\u0917\u093e\u0964"
            clips = await gateway.synthesize(text, "hi-IN")
            assert len(clips) == 1 and clips[0][:4] == b"RIFF"
            print("PASS bulbul:v3: generated in-memory WAV,", len(clips[0]), "bytes")
        except Exception as error:
            failures.append("tts")
            print("FAIL tts:", type(error).__name__, "status", getattr(error, "status_code", None))
        else:
            try:
                transcript = await gateway.transcribe(clips[0], "hi-IN")
                # Check the delay survives the synthetic speech round trip.
                assert "\u0938\u093e\u0924" in transcript or "7" in transcript
                print("PASS saaras:v4: nonempty Hindi transcript containing the seven-day delay")
            except Exception as error:
                failures.append("stt")
                print("FAIL stt:", type(error).__name__, "status", getattr(error, "status_code", None))
        if failures:
            raise SystemExit("Failed checks: " + ", ".join(failures))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chat-only", action="store_true")
    args = parser.parse_args()
    with asyncio.Runner(loop_factory=event_loop) as runner:
        runner.run(main(chat_only=args.chat_only))
