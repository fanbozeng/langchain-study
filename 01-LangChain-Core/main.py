from __future__ import annotations

from typing import Iterable

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda


def _to_messages(prompt_value_or_messages):
    if hasattr(prompt_value_or_messages, "to_messages"):
        return prompt_value_or_messages.to_messages()
    return prompt_value_or_messages


def mock_llm(prompt_value_or_messages):
    messages = _to_messages(prompt_value_or_messages)
    content = messages[-1].content
    return (
        "输出要求：严格 3 条 bullet。\n"
        f"- 要点1：{content}\n"
        "- 要点2：组件化（Prompt/Model/Parser）\n"
        "- 要点3：可替换（Mock→真实模型）"
    )


def mock_stream_llm(prompt_value_or_messages) -> Iterable[str]:
    text = mock_llm(prompt_value_or_messages)
    for chunk in text.split("\n"):
        yield chunk + "\n"


def main():
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "你是一个严谨的助手。"),
            ("human", "总结主题：{topic}"),
        ]
    )

    chain = prompt | RunnableLambda(mock_llm) | StrOutputParser()
    print("== invoke ==")
    print(chain.invoke({"topic": "LCEL 的组合与可替换性"}))
    print("")

    print("== batch ==")
    results = chain.batch([{"topic": "Prompt"}, {"topic": "Runnable"}, {"topic": "Parser"}])
    for i, r in enumerate(results, start=1):
        print(f"[{i}]\n{r}\n")

    print("== stream (manual) ==")
    stream_chain = prompt | RunnableLambda(mock_stream_llm)
    for chunk in stream_chain.invoke({"topic": "流式输出的思路"}):
        print(chunk, end="")


if __name__ == "__main__":
    main()
