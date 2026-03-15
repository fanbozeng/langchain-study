from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Literal, Optional, Type

from pydantic import BaseModel, ValidationError


class FunctionCallError(Exception):
    pass


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    args_model: Type[BaseModel]
    handler: Callable[[BaseModel], Any]

    def schema(self) -> Dict[str, Any]:
        return self.args_model.model_json_schema()


DecisionType = Literal["tool_call", "final"]


class LlmDecision(BaseModel):
    type: DecisionType
    name: Optional[str] = None
    arguments: Optional[Dict[str, Any]] = None
    answer: Optional[str] = None


class ToolDispatcher:
    def __init__(self, tools: List[ToolSpec]):
        self._tools = {t.name: t for t in tools}

    def list_tools(self) -> List[Dict[str, Any]]:
        return [
            {"name": t.name, "description": t.description, "schema": t.schema()}
            for t in self._tools.values()
        ]

    def execute(self, name: str, arguments: Dict[str, Any]) -> Any:
        tool = self._tools.get(name)
        if not tool:
            raise FunctionCallError(f"Tool not allowed: {name}")
        try:
            parsed = tool.args_model.model_validate(arguments)
        except ValidationError as e:
            raise FunctionCallError(f"Invalid arguments: {e.errors()}") from e
        return tool.handler(parsed)


def parse_llm_decision(text: str) -> LlmDecision:
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as e:
        raise FunctionCallError(f"LLM output is not JSON: {e}") from e

    try:
        return LlmDecision.model_validate(payload)
    except ValidationError as e:
        raise FunctionCallError(f"LLM decision schema mismatch: {e.errors()}") from e
