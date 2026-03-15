from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Any, Callable, Dict, List, Optional

from pydantic import BaseModel, ValidationError


class SkillError(Exception):
    pass


@dataclass(frozen=True)
class ToolSpec:
    name: str
    args_model: type[BaseModel]
    handler: Callable[[BaseModel], Any]


class ToolDispatcher:
    def __init__(self, tools: List[ToolSpec]):
        self._tools = {t.name: t for t in tools}

    def execute(self, name: str, arguments: Dict[str, Any]) -> Any:
        tool = self._tools.get(name)
        if not tool:
            raise SkillError(f"Tool not allowed: {name}")
        try:
            parsed = tool.args_model.model_validate(arguments)
        except ValidationError as e:
            raise SkillError(f"Invalid arguments: {e.errors()}") from e
        return tool.handler(parsed)


@dataclass
class SkillContext:
    audit: List[Dict[str, Any]]


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    can_handle: Callable[[str], bool]
    run: Callable[[str, SkillContext], str]


class SkillRegistry:
    def __init__(self, skills: List[Skill]):
        self._skills = skills

    def route(self, question: str) -> Skill:
        for s in self._skills:
            if s.can_handle(question):
                return s
        return self._skills[-1]


class CalcArgs(BaseModel):
    expression: str


def calc_tool(args: CalcArgs) -> Dict[str, Any]:
    if not re.fullmatch(r"[0-9+\-*/().\s]+", args.expression) or len(args.expression) > 200:
        raise ValueError("expression 含非法字符或过长")
    return {"result": eval(args.expression, {"__builtins__": {}}, {})}


class DateDiffArgs(BaseModel):
    date1: str
    date2: str


def date_diff_tool(args: DateDiffArgs) -> Dict[str, Any]:
    d1 = date.fromisoformat(args.date1)
    d2 = date.fromisoformat(args.date2)
    return {"days": abs((d2 - d1).days)}


def build_default_registry() -> SkillRegistry:
    dispatcher = ToolDispatcher(
        tools=[
            ToolSpec(name="calc", args_model=CalcArgs, handler=calc_tool),
            ToolSpec(name="date_diff", args_model=DateDiffArgs, handler=date_diff_tool),
        ]
    )

    def math_can_handle(q: str) -> bool:
        if re.search(r"\d{4}-\d{2}-\d{2}", q):
            return False
        return bool(re.search(r"[+*/()]", q) or re.search(r"\b\d+\s-\s\d+\b", q))

    def math_run(q: str, ctx: SkillContext) -> str:
        expr = re.findall(r"[\d+\-*/().\s]+", q)[-1].strip()
        ctx.audit.append({"skill": "math_skill", "tool": "calc", "expression": expr})
        out = dispatcher.execute("calc", {"expression": expr})
        return f"计算结果：{out['result']}"

    def date_can_handle(q: str) -> bool:
        return "多少天" in q and len(re.findall(r"\d{4}-\d{2}-\d{2}", q)) >= 2

    def date_run(q: str, ctx: SkillContext) -> str:
        ds = re.findall(r"\d{4}-\d{2}-\d{2}", q)
        args = {"date1": ds[0], "date2": ds[1]}
        ctx.audit.append({"skill": "date_skill", "tool": "date_diff", "args": args})
        out = dispatcher.execute("date_diff", args)
        return f"相差天数：{out['days']}"

    kb = {
        "rag": "RAG=检索增强生成：先检索证据，再基于证据生成回答，并输出引用。",
        "mcp": "MCP=模型上下文协议：用标准方式把工具/资源/提示暴露给客户端或 Agent。",
        "langgraph": "LangGraph=用状态机编排多步骤工作流：循环/分支/检查点/可恢复。",
        "function calling": "Function calling=模型输出结构化意图（name+args），运行时校验并执行。",
    }

    def kb_can_handle(q: str) -> bool:
        return True

    def kb_run(q: str, ctx: SkillContext) -> str:
        key = q.strip().lower()
        for k, v in kb.items():
            if k in key:
                ctx.audit.append({"skill": "kb_skill", "hit": k})
                return v
        ctx.audit.append({"skill": "kb_skill", "hit": None})
        return "我能处理：计算、日期差、或解释 RAG/MCP/LangGraph/Function calling。"

    skills = [
        Skill(name="math_skill", description="处理算术计算", can_handle=math_can_handle, run=math_run),
        Skill(name="date_skill", description="处理日期差", can_handle=date_can_handle, run=date_run),
        Skill(name="kb_skill", description="概念解释与回退", can_handle=kb_can_handle, run=kb_run),
    ]
    return SkillRegistry(skills)


def answer_with_skills(question: str) -> Dict[str, Any]:
    registry = build_default_registry()
    ctx = SkillContext(audit=[])
    skill = registry.route(question)
    answer = skill.run(question, ctx)
    return {"answer": answer, "skill": skill.name, "audit": ctx.audit}
