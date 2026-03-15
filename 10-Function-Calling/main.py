from __future__ import annotations

import json
import re
from datetime import date

from pydantic import BaseModel

from function_calling_runtime import FunctionCallError, ToolDispatcher, ToolSpec, parse_llm_decision


class CalcArgs(BaseModel):
    expression: str


def calc(args: CalcArgs) -> dict:
    if not re.fullmatch(r"[0-9+\-*/().\s]+", args.expression) or len(args.expression) > 200:
        raise ValueError("expression 含非法字符或过长")
    return {"result": eval(args.expression, {"__builtins__": {}}, {})}


class DateDiffArgs(BaseModel):
    date1: str
    date2: str


def date_diff(args: DateDiffArgs) -> dict:
    d1 = date.fromisoformat(args.date1)
    d2 = date.fromisoformat(args.date2)
    return {"days": abs((d2 - d1).days)}


def mock_llm(user_question: str) -> str:
    q = user_question.lower()
    if "多少天" in user_question and re.search(r"\d{4}-\d{2}-\d{2}", user_question):
        ds = re.findall(r"\d{4}-\d{2}-\d{2}", user_question)
        return json.dumps(
            {"type": "tool_call", "name": "date_diff", "arguments": {"date1": ds[0], "date2": ds[1]}},
            ensure_ascii=False,
        )
    if re.search(r"\b\d+\s*[+\-*/]\s*\d+\b", q):
        expr = re.findall(r"[\d+\-*/().\s]+", user_question)[-1].strip()
        return json.dumps({"type": "tool_call", "name": "calc", "arguments": {"expression": expr}}, ensure_ascii=False)
    if "坏json" in user_question:
        return "{not-json"
    if "缺参数" in user_question:
        return json.dumps({"type": "tool_call", "name": "date_diff", "arguments": {"date1": "2026-01-01"}}, ensure_ascii=False)
    if "非法工具" in user_question:
        return json.dumps({"type": "tool_call", "name": "shell_exec", "arguments": {"cmd": "rm -rf /"}}, ensure_ascii=False)
    return json.dumps({"type": "final", "answer": "我可以做计算、日期差、或输出结构化工具调用。"}, ensure_ascii=False)


def run_once(dispatcher: ToolDispatcher, user_question: str) -> dict:
    raw = mock_llm(user_question)
    try:
        decision = parse_llm_decision(raw)
    except FunctionCallError as e:
        return {"ok": False, "error": str(e), "raw": raw}

    if decision.type == "final":
        return {"ok": True, "type": "final", "answer": decision.answer}

    name = decision.name or ""
    args = decision.arguments or {}
    try:
        out = dispatcher.execute(name, args)
        return {"ok": True, "type": "tool_call", "name": name, "arguments": args, "output": out}
    except Exception as e:
        return {"ok": False, "type": "tool_call", "name": name, "arguments": args, "error": str(e)}


def main():
    dispatcher = ToolDispatcher(
        tools=[
            ToolSpec(name="calc", description="计算简单表达式", args_model=CalcArgs, handler=calc),
            ToolSpec(name="date_diff", description="计算日期差", args_model=DateDiffArgs, handler=date_diff),
        ]
    )

    cases = [
        "请计算 12*(3+4)",
        "2026-01-01 到 2026-01-10 相差多少天？",
        "坏json",
        "缺参数",
        "非法工具",
    ]
    for q in cases:
        print(q)
        print(json.dumps(run_once(dispatcher, q), ensure_ascii=False, indent=2))
        print("")


if __name__ == "__main__":
    main()

