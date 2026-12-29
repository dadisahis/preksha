"""Translate at the edges, so planning, filters and narration all run in English."""
import logging
import re
import unicodedata
from collections import Counter
from decimal import Decimal

import httpx
from sarvamai.core import ApiError

logger = logging.getLogger(__name__)

# mayura:v1 accepts 1,000 characters per request.
LIMIT = 1000
ERRORS = (ValueError, ApiError, httpx.HTTPError, TimeoutError)


def chunks(text: str) -> list[str]:
    parts, current = [], ""
    for sentence in re.split(r"(?<=[.!?|])\s+", text.strip()):
        if len(sentence) > LIMIT:
            raise ValueError("Sentence is too long to translate")
        if current and len(current) + len(sentence) + 1 > LIMIT:
            parts.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    return [*parts, current] if current else parts


def numbers(text: str) -> Counter:
    """Every figure by value, whatever its script, grouping or trailing zeros."""
    latin = "".join(str(unicodedata.decimal(c)) if unicodedata.category(c) == "Nd" else c for c in text)
    return Counter(Decimal(n.replace(",", "")) for n in re.findall(r"\d+(?:,\d+)*(?:\.\d+)?", latin))


async def translate(gateway, text: str, source: str, target: str, script_style: str = "native") -> str:
    if not text.strip():
        return text
    output = [await gateway.translate(
        part, source, target, romanized=script_style == "romanized") for part in chunks(text)]
    return " ".join(output)


async def to_english(gateway, text: str, source: str) -> str | None:
    try:
        return await translate(gateway, text, source, "en-IN")
    except ERRORS as error:
        logger.warning("Question translation failed (%s)", type(error).__name__)
        return None


async def from_english(gateway, text: str, target: str, script_style: str) -> str | None:
    """Return None, never altered figures, when the translation cannot be trusted."""
    try:
        translated = await translate(gateway, text, "en-IN", target, script_style)
    except ERRORS as error:
        logger.warning("Answer translation failed (%s)", type(error).__name__)
        return None
    if numbers(translated) != numbers(text):
        logger.warning("Answer translation rejected: figures changed")
        return None
    return translated
