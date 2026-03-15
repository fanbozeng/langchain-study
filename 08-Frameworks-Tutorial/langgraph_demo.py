from __future__ import annotations

import json
import re
from typing import Any, Literal, TypedDict

from langchain_core.tools import tool
from langgraph.graph import END, StateGraph


class State(TypedDict, total=False):
    question: str
    route: Literal["tool", "direct"]
    tool_name: str
    tool_args: dict[str, Any]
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
    if re.search(r"\b\d+\s*[+\-*/]\s*\d+\b", q):
        expr = re.findall(r"[\d+\-*/().\s]+", q)[-1].strip()
        return {"route": "tool", "tool_name": "calc", "tool_args": {"expression": expr}}
    return {"route": "direct"}


def do_tool_node(state: State) -> State:
    if state.get("tool_name") != "calc":
        return {"observation": "ERROR: tool not allowed"}
    try:
        obs = calc.invoke(state.get("tool_args", {}))
        return {"observation": str(obs)}
    except Exception as e:
        return {"observation": f"ERROR: {e}"}


def respond_node(state: State) -> State:
    if state.get("route") == "direct":
        return {"answer": "我目前只演示计算类工具调用：例如“12*(3+4)”。"}
    obs = state.get("observation", "")
    if obs.startswith("ERROR:"):
        return {"answer": f"工具执行失败：{obs}"}
    return {"answer": f"计算结果：{obs}"}


def route_edge(state: State) -> str:
    return "tool" if state.get("route") == "tool" else "direct"


def build_app():
    graph = StateGraph(State)
    graph.add_node("route", route_node)
    graph.add_node("do_tool", do_tool_node)
    graph.add_node("respond", respond_node)
    graph.set_entry_point("route")
    graph.add_conditional_edges("route", route_edge, {"tool": "do_tool", "direct": "respond"})
    graph.add_edge("do_tool", "respond")
    graph.add_edge("respond", END)
    return graph.compile()


def main():
    app = build_app()
    for q in ["请计算 12*(3+4)", "给个学习建议"]:
        out = app.invoke({"question": q})
        print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
