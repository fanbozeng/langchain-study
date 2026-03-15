from __future__ import annotations

import hashlib
import math
import re
import uuid
from dataclasses import dataclass
from typing import Any

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

from langchain_core.documents import Document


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


def retrieve(question: str, docs: list[Document], k: int = 2) -> list[Retrieved]:
    q = hash_embedding(question)
    scored: list[Retrieved] = []
    for d in docs:
        scored.append(Retrieved(doc=d, score=cosine(q, hash_embedding(d.page_content))))
    scored.sort(key=lambda x: x.score, reverse=True)
    return scored[:k]


def rag_answer(question: str, docs: list[Document]) -> dict[str, Any]:
    top = retrieve(question, docs, k=2)
    citations = [t.doc.metadata.get("source", "unknown") for t in top]
    evidence = "；".join(t.doc.page_content for t in top)
    answer = f"基于证据：{evidence}\n\n结论：{question}（示例回答）"
    return {"answer": answer, "citations": citations}


def safe_calc(expression: str) -> str:
    allowed = re.compile(r"^[0-9+\-*/().\s]+$")
    if not allowed.match(expression) or len(expression) > 200:
        raise ValueError("expression 含非法字符或过长")
    return str(eval(expression, {"__builtins__": {}}, {}))


def agent_answer(question: str) -> dict[str, Any]:
    steps: list[dict[str, Any]] = []
    if re.search(r"\b\d+\s*[+\-*/]\s*\d+\b", question):
        expr = re.findall(r"[\d+\-*/().\s]+", question)[-1].strip()
        try:
            out = safe_calc(expr)
            steps.append({"tool": "calc", "args": {"expression": expr}, "obs": out})
            return {"answer": f"计算结果：{out}", "steps": steps}
        except Exception as e:
            steps.append({"tool": "calc", "args": {"expression": expr}, "obs": f"ERROR: {e}"})
            return {"answer": f"无法计算：{e}", "steps": steps}
    return {"answer": "该 Agent 目前支持简单计算类问题。", "steps": steps}


docs = [
    Document(
        page_content="RAG 是检索增强生成：先检索证据，再基于证据生成回答，并输出引用。",
        metadata={"source": "rag_concepts"},
    ),
    Document(
        page_content="LangGraph 用状态机编排多步骤工作流，适合构建可控、可恢复的 Agent。",
        metadata={"source": "langgraph_intro"},
    ),
    Document(
        page_content="LangChain 提供 Prompt、Runnable、Parser 等组件，便于组合 LLM 应用。",
        metadata={"source": "langchain_intro"},
    ),
]


class AskRequest(BaseModel):
    question: str


class AgentRequest(BaseModel):
    question: str


app = FastAPI(title="LangChain/LangGraph Capstone", version="0.1.0")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/ask")
def ask(req: AskRequest):
    request_id = uuid.uuid4().hex
    result = rag_answer(req.question, docs)
    return {"request_id": request_id, **result}


@app.post("/agent")
def agent(req: AgentRequest):
    request_id = uuid.uuid4().hex
    result = agent_answer(req.question)
    return {"request_id": request_id, **result}


def main():
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
