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


@tool
def kb_search(query: str) -> str:
    """在内置小型知识库中按关键词检索解释。"""
    kb = {
        "rag": "RAG=检索增强生成：先检索证据，再基于证据生成回答，并输出引用。",
        "langgraph": "LangGraph=用状态机编排多步骤工作流：循环/分支/检查点/可恢复。",
    }
    return kb.get(query.strip().lower(), "未找到相关条目。")


def route_node(state: State) -> State:
    q = state["question"].lower()
    if re.search(r"\b\d+\s*[+\-*/]\s*\d+\b", q):
        expr = re.findall(r"[\d+\-*/().\s]+", q)[-1].strip()
        return {
            "route": "tool",
            "tool_name": "calc",
            "tool_args": {"expression": expr},
        }
    if "rag" in q:
        return {"route": "tool", "tool_name": "kb_search", "tool_args": {"query": "rag"}}
    if "langgraph" in q:
        return {
            "route": "tool",
            "tool_name": "kb_search",
            "tool_args": {"query": "langgraph"},
        }
    return {"route": "direct"}


def do_tool_node(state: State) -> State:
    name = state.get("tool_name", "")
    args = state.get("tool_args", {})
    tools = {"calc": calc, "kb_search": kb_search}
    if name not in tools:
        return {"observation": f"ERROR: tool not allowed: {name}"}
    try:
        obs = tools[name].invoke(args)
        return {"observation": str(obs)}
    except Exception as e:
        return {"observation": f"ERROR: {e}"}


def respond_node(state: State) -> State:
    if state.get("route") == "direct":
        return {"answer": "我可以帮你做计算或解释概念：试试问“解释 RAG”或“12*(3+4)”。"}
    obs = state.get("observation", "")
    if obs.startswith("ERROR:"):
        return {"answer": f"工具执行失败：{obs}\n建议：检查输入格式或换一种问法。"}
    tool_name = state.get("tool_name", "tool")
    return {"answer": f"已通过 {tool_name} 得到结果：{obs}"}


def route_edge(state: State) -> str:
    return "tool" if state.get("route") == "tool" else "direct"


def main():
    graph = StateGraph(State)
    graph.add_node("route", route_node)
    graph.add_node("do_tool", do_tool_node)
    graph.add_node("respond", respond_node)

    graph.set_entry_point("route")
    graph.add_conditional_edges("route", route_edge, {"tool": "do_tool", "direct": "respond"})
    graph.add_edge("do_tool", "respond")
    graph.add_edge("respond", END)

    app = graph.compile()

    for q in ["请计算 12*(3+4)", "解释一下 RAG", "给个学习建议"]:
        out = app.invoke({"question": q})
        print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
