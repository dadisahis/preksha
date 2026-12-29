"""Match a question to the person's own tags. Literal matching only, so nothing is guessed."""
import re

# Questions about hypothetical or future money belong to the existing planner.
NOT_HISTORY = re.compile(r"\b(if|cut|reduce|save|afford|upcoming|will|next)\b", re.I)
FOLLOW_UP = re.compile(r"^\s*(and|what about|how about)\b", re.I)
DIMENSIONS = (("merchant", "counterparty"), ("category", "category"),
              ("payment", "payment_channel"), ("channel", "payment_channel"))


def _mentions(text: str, term: str) -> bool:
    term = term.strip()
    return len(term) > 2 and bool(re.search(rf"(?<!\w){re.escape(term)}(?!\w)", text, re.I))


def explicit_tags(text: str, tags) -> list:
    """Resolve @ mentions against this user's saved names, longest name first."""
    spans = []
    for tag in sorted(tags, key=lambda item: len(item.name), reverse=True):
        pattern = rf"(?<!\w)@{re.escape(tag.name)}(?![\w-])"
        for match in re.finditer(pattern, text, re.I):
            if not any(match.start() < end and start < match.end() for start, end, _ in spans):
                spans.append((match.start(), match.end(), tag))
    found = [tag for _, _, tag in sorted(spans, key=lambda span: span[0])]
    unique, seen = [], set()
    for tag in found:
        if tag.name not in seen:
            unique.append(tag)
            seen.add(tag.name)
    return unique


def match_tags(text: str, tags, previous: tuple[str, ...] = ()) -> list:
    """A tag matches by its name, or by a comma-separated keyword in its description."""
    if NOT_HISTORY.search(text):
        return []
    # A chosen @ mention takes priority over loose name/description matches.
    explicit = explicit_tags(text, tags)
    if explicit:
        return explicit
    found = [tag for tag in tags if _mentions(text, tag.name)]
    if not found:
        found = [tag for tag in tags
                 if any(_mentions(text, term) for term in (tag.description or "").split(","))]
    if not found and previous and FOLLOW_UP.match(text):
        found = [tag for tag in tags if tag.name in previous]
    return found


def tag_dimension(text: str) -> str:
    return next((dimension for word, dimension in DIMENSIONS
                 if re.search(rf"\b(by|per|which) {word}", text, re.I)), "month")
