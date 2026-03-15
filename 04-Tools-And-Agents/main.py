from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Callable

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_core.tools import tool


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
    key = query.strip().lower()
    return kb.get(key, "未找到相关条目，请换关键词。")


ToolFn = Callable[..., Any]


@dataclass
class AgentResult:
    answer: str
    steps: list[str]


def _to_messages(prompt_value_or_messages):
    if hasattr(prompt_value_or_messages, "to_messages"):
        return prompt_value_or_messages.to_messages()
    return prompt_value_or_messages


def mock_llm(prompt_value_or_messages) -> str:
    messages = _to_messages(prompt_value_or_messages)
    text = messages[-1].content.lower()
    if re.search(r"\b\d+\s*[+\-*/]\s*\d+\b", text):
        expr = re.findall(r"[\d+\-*/().\s]+", text)[-1].strip()
        return f"TOOL: calc | {json.dumps({'expression': expr}, ensure_ascii=False)}"
    if "rag" in text:
        return f"TOOL: kb_search | {json.dumps({'query': 'rag'}, ensure_ascii=False)}"
    if "langgraph" in text:
        return f"TOOL: kb_search | {json.dumps({'query': 'langgraph'}, ensure_ascii=False)}"
    return "FINAL: 我可以帮你做计算、查知识库，或把任务拆成可执行步骤。"


def parse_action(text: str) -> tuple[str, dict[str, Any]] | tuple[None, None]:
    m = re.match(r"^TOOL:\s*(\w+)\s*\|\s*(\{.*\})\s*$", text.strip())
    if not m:
        return None, None
    name = m.group(1)
    args = json.loads(m.group(2))
    return name, args


def run_agent(question: str, max_steps: int = 3) -> AgentResult:
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "你是一个工具型 Agent。只允许两种输出："
                "1) TOOL: <name> | <json>  2) FINAL: <answer>。",
            ),
            ("human", "用户问题：{question}\n\n已完成步骤：\n{scratchpad}"),
        ]
    )

    tools: dict[str, ToolFn] = {"calc": calc, "kb_search": kb_search}

    scratchpad = ""
    steps: list[str] = []
    for _ in range(max_steps):
        llm_out = (prompt | RunnableLambda(mock_llm)).invoke(
            {"question": question, "scratchpad": scratchpad}
        )

        if llm_out.startswith("FINAL:"):
            return AgentResult(answer=llm_out[len("FINAL:") :].strip(), steps=steps)

        tool_name, tool_args = parse_action(llm_out)
        if not tool_name or tool_name not in tools:
            return AgentResult(answer=f"无法解析或不允许的工具调用：{llm_out}", steps=steps)

        try:
            obs = tools[tool_name].invoke(tool_args)
        except Exception as e:
            obs = f"ERROR: {e}"

        step = f"action={tool_name} args={tool_args} obs={obs}"
        steps.append(step)
        scratchpad += step + "\n"

    return AgentResult(answer="达到最大步数上限，已停止。", steps=steps)


def main():
    for q in ["请计算 12*(3+4)", "解释一下 RAG", "LangGraph 是什么？"]:
        r = run_agent(q)
        print("Q:", q)
        print("A:", r.answer)
        if r.steps:
            print("Steps:")
            for s in r.steps:
                print("-", s)
        print("")


if __name__ == "__main__":
    main()
