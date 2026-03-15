from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda


def _to_messages(prompt_value_or_messages):
    if hasattr(prompt_value_or_messages, "to_messages"):
        return prompt_value_or_messages.to_messages()
    return prompt_value_or_messages


def mock_llm(prompt_value_or_messages):
    messages = _to_messages(prompt_value_or_messages)
    user_text = messages[-1].content
    return (
        f"- 关键点1：{user_text}\n"
        "- 关键点2：链式组合（prompt | model | parser）\n"
        "- 关键点3：离线可测、上线可换真实模型"
    )


def main():
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "你是一个严谨的助手。"),
            ("human", "用三点总结：{topic}"),
        ]
    )

    chain = prompt | RunnableLambda(mock_llm) | StrOutputParser()
    result = chain.invoke({"topic": "LangChain/LangGraph 学习路径"})
    print(result)


if __name__ == "__main__":
    main()
