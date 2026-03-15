from __future__ import annotations

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda


def _to_messages(prompt_value_or_messages):
    if hasattr(prompt_value_or_messages, "to_messages"):
        return prompt_value_or_messages.to_messages()
    return prompt_value_or_messages


def mock_llm(prompt_value_or_messages) -> str:
    messages = _to_messages(prompt_value_or_messages)
    user_text = messages[-1].content
    return f"OK: {user_text}"


def main():
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "你是一个严谨的助手。"),
            ("human", "把下面内容改写成更正式的中文：{text}"),
        ]
    )

    chain = prompt | RunnableLambda(mock_llm) | StrOutputParser()
    out = chain.invoke({"text": "这个框架还挺好用的。"})
    print(out)


if __name__ == "__main__":
    main()
