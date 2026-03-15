from __future__ import annotations

import json
from typing import Literal

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from pydantic import BaseModel, ValidationError


class SupportTicket(BaseModel):
    user: str
    issue: str
    priority: Literal["low", "medium", "high"]
    tags: list[str]


def _to_messages(prompt_value_or_messages):
    if hasattr(prompt_value_or_messages, "to_messages"):
        return prompt_value_or_messages.to_messages()
    return prompt_value_or_messages


def mock_llm(prompt_value_or_messages):
    messages = _to_messages(prompt_value_or_messages)
    text = messages[-1].content
    priority: Literal["low", "medium", "high"] = "medium"
    if "无法" in text or "失败" in text or "报错" in text:
        priority = "high"
    if "咨询" in text or "怎么" in text:
        priority = "medium"

    data = {
        "user": "匿名用户",
        "issue": text[:60],
        "priority": priority,
        "tags": ["support", "triage"],
    }
    return json.dumps(data, ensure_ascii=False)


def parse_ticket(raw_text: str) -> SupportTicket:
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"模型输出不是合法 JSON：{e}\n原始输出：{raw_text}") from e

    try:
        return SupportTicket.model_validate(payload)
    except ValidationError as e:
        raise ValueError(f"模型输出不符合 schema：{e}\n原始输出：{raw_text}") from e


def main():
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "你是一个信息抽取器，只输出 JSON。"),
            (
                "human",
                "从下面对话中抽取工单字段（user/issue/priority/tags）。对话：{dialog}",
            ),
        ]
    )

    chain = (
        prompt
        | RunnableLambda(mock_llm)
        | StrOutputParser()
        | RunnableLambda(parse_ticket)
    )

    dialog = "用户：我登录一直失败，提示 401。已经重置密码还是不行。"
    ticket = chain.invoke({"dialog": dialog})
    print(ticket.model_dump())


if __name__ == "__main__":
    main()
