from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date
from typing import Any, Callable, Dict, List, Literal, Optional, Type

from pydantic import BaseModel, ValidationError


class AgentError(Exception):
    pass


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    args_model: Type[BaseModel]
    handler: Callable[[BaseModel], Any]


class ToolDispatcher:
    def __init__(self, tools: List[ToolSpec]):
        self._tools = {t.name: t for t in tools}

    def execute(self, name: str, arguments: Dict[str, Any]) -> Any:
        tool = self._tools.get(name)
        if not tool:
            raise AgentError(f"Tool not allowed: {name}")
        try:
            parsed = tool.args_model.model_validate(arguments)
        except ValidationError as e:
            raise AgentError(f"Invalid arguments: {e.errors()}") from e
        return tool.handler(parsed)


DecisionType = Literal["tool_call", "final"]


class Decision(BaseModel):
    type: DecisionType
    name: Optional[str] = None
    arguments: Optional[Dict[str, Any]] = None
    answer: Optional[str] = None


def parse_decision(text: str) -> Decision:
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as e:
        raise AgentError(f"LLM output is not JSON: {e}") from e
    try:
        return Decision.model_validate(payload)
    except ValidationError as e:
        raise AgentError(f"Decision schema mismatch: {e.errors()}") from e


class CalcArgs(BaseModel):
    expression: str


def calc(args: CalcArgs) -> Dict[str, Any]:
    if not re.fullmatch(r"[0-9+\-*/().\s]+", args.expression) or len(args.expression) > 200:
        raise ValueError("expression 含非法字符或过长")
    return {"result": eval(args.expression, {"__builtins__": {}}, {})}


class DateDiffArgs(BaseModel):
    date1: str
    date2: str


def date_diff(args: DateDiffArgs) -> Dict[str, Any]:
    d1 = date.fromisoformat(args.date1)
    d2 = date.fromisoformat(args.date2)
    return {"days": abs((d2 - d1).days)}


def mock_llm(question: str, history: List[Dict[str, Any]]) -> str:
    q = question.lower()
    if history and history[-1].get("type") == "tool" and history[-1].get("error"):
        return json.dumps({"type": "final", "answer": "工具执行失败，请检查输入格式后重试。"}, ensure_ascii=False)

    if "多少天" in question and re.search(r"\d{4}-\d{2}-\d{2}", question):
        ds = re.findall(r"\d{4}-\d{2}-\d{2}", question)
        return json.dumps(
            {"type": "tool_call", "name": "date_diff", "arguments": {"date1": ds[0], "date2": ds[1]}},
            ensure_ascii=False,
        )

    if re.search(r"\b\d+\s*[+\-*/]\s*\d+\b", q):
        expr = re.findall(r"[\d+\-*/().\s]+", question)[-1].strip()
        return json.dumps({"type": "tool_call", "name": "calc", "arguments": {"expression": expr}}, ensure_ascii=False)

    return json.dumps({"type": "final", "answer": "我目前演示：计算与日期差。"}, ensure_ascii=False)


@dataclass
class AgentResult:
    answer: str
    history: List[Dict[str, Any]]


def run_agent(question: str, max_steps: int = 3) -> AgentResult:
    dispatcher = ToolDispatcher(
        tools=[
            ToolSpec(name="calc", description="计算简单表达式", args_model=CalcArgs, handler=calc),
            ToolSpec(name="date_diff", description="计算日期差", args_model=DateDiffArgs, handler=date_diff),
        ]
    )

    history: List[Dict[str, Any]] = []
    for _ in range(max_steps):
        raw = mock_llm(question, history)
        decision = parse_decision(raw)
        if decision.type == "final":
            return AgentResult(answer=decision.answer or "", history=history)

        name = decision.name or ""
        args = decision.arguments or {}
        try:
            out = dispatcher.execute(name, args)
            history.append({"type": "tool", "name": name, "arguments": args, "output": out})
        except Exception as e:
            history.append({"type": "tool", "name": name, "arguments": args, "error": str(e)})

    return AgentResult(answer="达到最大步数上限，已停止。", history=history)

