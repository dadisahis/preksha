"""Small typed dispatcher for application tools."""
from dataclasses import dataclass, field
from datetime import date
from typing import Protocol
from uuid import UUID

from pydantic import BaseModel

from app.dates import current_date_in_india


@dataclass(frozen=True)
class ToolContext:
    user_id: UUID
    reference_date: date = field(default_factory=current_date_in_india)


class Tool(Protocol):
    name: str
    description: str
    input_schema: type[BaseModel]

    async def execute(self, arguments: BaseModel, context: ToolContext) -> BaseModel: ...


class ToolRegistry:
    def __init__(self, tools: list[Tool]):
        self.tools = {}
        for tool in tools:
            if tool.name in self.tools:
                raise ValueError("Duplicate tool name")
            self.tools[tool.name] = tool

    def catalogue(self) -> list[dict[str, str]]:
        return [{"name": tool.name, "description": tool.description}
                for tool in self.tools.values()]

    async def execute(self, name: str, arguments: dict, context: ToolContext) -> BaseModel:
        if name not in self.tools:
            raise ValueError("Unknown tool")
        tool = self.tools[name]
        validated = tool.input_schema.model_validate(arguments)
        return await tool.execute(validated, context)
