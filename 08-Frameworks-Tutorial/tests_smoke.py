from __future__ import annotations

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

from langgraph_demo import build_app


def _to_messages(prompt_value_or_messages):
    if hasattr(prompt_value_or_messages, "to_messages"):
        return prompt_value_or_messages.to_messages()
    return prompt_value_or_messages


def fake_llm(prompt_value_or_messages) -> str:
    messages = _to_messages(prompt_value_or_messages)
    return f"OK: {messages[-1].content}"


def test_langchain_prompt_contract():
    prompt = ChatPromptTemplate.from_messages(
        [("system", "S"), ("human", "Hello {name}")]
    )
    chain = prompt | RunnableLambda(fake_llm) | StrOutputParser()
    out = chain.invoke({"name": "Alice"})
    assert out.startswith("OK: ")
    assert "Alice" in out


def test_langgraph_routing_and_tool():
    app = build_app()
    out1 = app.invoke({"question": "请计算 12*(3+4)"})
    assert out1["answer"].startswith("计算结果：")
    out2 = app.invoke({"question": "给个学习建议"})
    assert "只演示计算" in out2["answer"]


def main():
    test_langchain_prompt_contract()
    test_langgraph_routing_and_tool()
    print("OK: smoke tests passed")


if __name__ == "__main__":
    main()
