from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda


def hash_embedding(text: str, dim: int = 128) -> list[float]:
    vec = [0.0] * dim
    for token in text.lower().split():
        digest = hashlib.md5(token.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:2], "little") % dim
        sign = 1.0 if digest[2] % 2 == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


@dataclass(frozen=True)
class Retrieved:
    doc: Document
    score: float


def retrieve(question: str, docs: list[Document], k: int = 3) -> list[Retrieved]:
    q = hash_embedding(question)
    scored: list[Retrieved] = []
    for d in docs:
        score = cosine(q, hash_embedding(d.page_content))
        scored.append(Retrieved(doc=d, score=score))
    scored.sort(key=lambda x: x.score, reverse=True)
    return scored[:k]


def format_context(items: list[Retrieved]) -> str:
    lines: list[str] = []
    for i, it in enumerate(items, start=1):
        src = it.doc.metadata.get("source", f"doc{i}")
        lines.append(f"[{i}] source={src} score={it.score:.3f}\n{it.doc.page_content}")
    return "\n\n".join(lines)


def _to_messages(prompt_value_or_messages):
    if hasattr(prompt_value_or_messages, "to_messages"):
        return prompt_value_or_messages.to_messages()
    return prompt_value_or_messages


def mock_llm(prompt_value_or_messages):
    messages = _to_messages(prompt_value_or_messages)
    user_text = messages[-1].content
    return (
        "回答（基于给定证据）：\n"
        f"{user_text}\n\n"
        "引用：\n"
        "- [1]\n"
        "- [2]\n"
    )


def main():
    docs = [
        Document(
            page_content="LangChain 提供组件化抽象，用于构建基于 LLM 的应用：Prompt、模型、解析器与链路组合。",
            metadata={"source": "langchain_intro"},
        ),
        Document(
            page_content="RAG 是检索增强生成：先从外部知识库检索证据，再让模型基于证据生成回答，并输出引用以便审计。",
            metadata={"source": "rag_concepts"},
        ),
        Document(
            page_content="LangGraph 用状态机方式编排多步骤工作流，支持循环、分支、检查点与可恢复执行，适合构建 Agent。",
            metadata={"source": "langgraph_intro"},
        ),
    ]

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "你是一个只根据证据回答的问题解答助手。"),
            (
                "human",
                "问题：{question}\n\n证据：\n{context}\n\n要求：基于证据回答，并在末尾给出引用编号列表。",
            ),
        ]
    )

    def rag_inputs(payload: dict) -> dict:
        question = payload["question"]
        top = retrieve(question, docs, k=2)
        return {"question": question, "context": format_context(top)}

    chain = (
        RunnableLambda(rag_inputs)
        | prompt
        | RunnableLambda(mock_llm)
        | StrOutputParser()
    )

    print(chain.invoke({"question": "RAG 是什么？为什么要引用？"}))


if __name__ == "__main__":
    main()
