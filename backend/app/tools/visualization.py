"""Render only a server-selected, scoped breakdown. No SQL or model calls."""
import re
import unicodedata
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.schemas.visualization import ComponentSelection, ExecutionResult
from app.services.visualization import spending_components
from app.tools.breakdown import Breakdown
from app.tools.registry import ToolContext
from app.tools.report import ReportResult
from app.visualizations.registry import BreakdownView, CIRCULAR, ShareParams


@dataclass(frozen=True, kw_only=True)
class ViewContext(ToolContext):
    # Server-only facts never enter the model-facing arguments.
    result: ReportResult | Breakdown
    execution: ExecutionResult


class RenderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: BreakdownView | None
    params: ShareParams | None = None


class RenderResult(BaseModel):
    components: list[ComponentSelection]
    display: BreakdownView | None
    fallback: Literal["shares", "single", "empty"] | None = None


class RenderVisualizationTool:
    name = "render_visualization"
    description = "Display a current or previous breakdown using a supported chart or table."
    input_schema = RenderRequest

    async def execute(self, arguments: RenderRequest, context: ViewContext) -> RenderResult:
        if not isinstance(context, ViewContext):
            raise ValueError("A verified report is required")
        components = spending_components(context.result, context.execution, arguments.type, [], arguments.params)
        if not components:
            return RenderResult(components=[], display=None, fallback="empty")
        display = components[-1].type
        fallback = None
        if arguments.type and arguments.type != display:
            fallback = "shares" if arguments.type in CIRCULAR else "single"
        return RenderResult(components=components, display=display, fallback=fallback)


# Only a complete presentation command can override a conflicting planner action.
# A date, filter, negation, comparison or other substantive text stays with the planner.
_COMMAND = re.compile(
    r"(?:(?:please|can|could|would|you|give|me|show|draw|make|turn|display|plot|"
    r"convert|switch|change|this|that|it|same|data|as|into|to|in|a|an|the|"
    r"iska|ise|isko|इसे|इसका|मुझे) )*"
    r"(?P<key>pie|donut|doughnut|bar|line|table|पाई|डोनट|बार|लाइन|तालिका)"
    r"(?: ?(?:chart|graph|view|चार्ट|ग्राफ))?"
    r"(?: (?:please|dikhao|banao|mein|में|दिखाओ|बनाओ))*"
)
_ALIASES = {"doughnut": "donut", "पाई": "pie", "डोनट": "donut",
            "बार": "bar", "लाइन": "line", "तालिका": "table"}


def display_command(text: str) -> str | None:
    normalized = unicodedata.normalize("NFKC", text).casefold().strip(" ?!.,।")
    match = _COMMAND.fullmatch(" ".join(normalized.split()))
    if match:
        key = match["key"]
        return _ALIASES.get(key, key)
    return None
