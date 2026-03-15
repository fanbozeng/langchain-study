from __future__ import annotations

import json
import re
from typing import Any, TypedDict

from langchain_core.tools import tool
from langgraph.graph import END, StateGraph


class State(TypedDict, total=False):
    question: str
    expression: str
    attempts: int
    observation: str
    answer: str


@tool
def calc(expression: str) -> str:
    """计算简单算术表达式（仅允许数字与 +-*()/ .）。"""
    allowed = re.compile(r"^[0-9+\-*/().\s]+$")
    if not allowed.match(expression) or len(expression) > 200:
        raise ValueError("expression 含非法字符或过长")
    return str(eval(expression, {"__builtins__": {}}, {}))


def route_node(state: State) -> State:
    q = state["question"]
    expr = re.findall(r"[\d+\-*/().\s]+", q)
    expression = (expr[-1] if expr else "").strip()
    return {"expression": expression, "attempts": 0}


def do_tool_node(state: State) -> State:
    attempts = int(state.get("attempts", 0))
    expression = state.get("expression", "")
    try:
        out = calc.invoke({"expression": expression})
        return {"observation": out, "attempts": attempts}
    except Exception as e:
        return {"observation": f"ERROR: {e}", "attempts": attempts}


def repair_node(state: State) -> State:
    attempts = int(state.get("attempts", 0)) + 1
    expression = state.get("expression", "")
    repaired = re.sub(r"[^0-9+\-*/().\s]", "", expression)
    repaired = re.sub(r"\s+", " ", repaired).strip()
    if repaired == expression:
        repaired = repaired.replace("..", ".")
    return {"expression": repaired, "attempts": attempts}


def respond_node(state: State) -> State:
    obs = state.get("observation", "")
    if obs.startswith("ERROR:"):
        return {
            "answer": f"无法完成计算：{obs}\n建议：提供仅包含数字与 +-*()/ 的表达式。",
        }
    return {"answer": f"计算结果：{obs}"}


def next_edge(state: State) -> str:
    obs = state.get("observation", "")
    attempts = int(state.get("attempts", 0))
    if obs.startswith("ERROR:") and attempts < 2:
        return "repair"
    return "respond"


def main():
    graph = StateGraph(State)
    graph.add_node("route", route_node)
    graph.add_node("do_tool", do_tool_node)
    graph.add_node("repair", repair_node)
    graph.add_node("respond", respond_node)

    graph.set_entry_point("route")
    graph.add_edge("route", "do_tool")
    graph.add_conditional_edges("do_tool", next_edge, {"repair": "repair", "respond": "respond"})
    graph.add_edge("repair", "do_tool")
    graph.add_edge("respond", END)

    app = graph.compile()

    cases = [
        "请计算 12*(3+4)",
        "请计算 12*(3+4) + abc",
        "请计算 1 + 2 + @@@",
    ]
    for q in cases:
        out = app.invoke({"question": q})
        print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
