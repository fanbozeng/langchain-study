# 01 - LangChain 核心概念与 LCEL

## 学习目标

- 理解 LangChain 的“组件化”思想：Prompt / Model / Parser / Runnable
- 掌握 LCEL（LangChain Expression Language）组合方式：`a | b | c`
- 能把一个“任务”拆成可测、可替换的链路，并通过输入/输出契约稳定迭代

## 前置知识

- Python 函数与字典
- 基础 JSON 概念
- 已完成 [00-QuickStart](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/00-QuickStart/README.md)

## 参考资料

- LCEL：https://python.langchain.com/docs/concepts/lcel/
- Runnable 概念：https://python.langchain.com/docs/concepts/runnables/
- 输出解析器：https://python.langchain.com/docs/concepts/output_parsers/

## 关键概念解释

- Runnable：可被 `invoke/batch/stream` 的计算单元（函数也能包装成 Runnable）
- PromptTemplate：把输入变量渲染成消息/文本的模板
- OutputParser：把模型输出转成程序友好的结构（字符串、JSON、Pydantic）
- 可替换性：先用 Mock LLM 跑通链路，再切换真实模型，不改业务结构

## 代码示例

本模块示例展示：

- 用 `ChatPromptTemplate` 构造消息
- 用 `RunnableLambda` 实现离线可控的“模型”
- 用 `StrOutputParser` 标准化输出
- 用 `batch` 批处理与 `stream` 流式思维（此处用迭代模拟）

### 依赖清单

- 见项目根目录 [requirements.txt](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/requirements.txt)

### 运行说明

```bash
source .venv/bin/activate
python 01-LangChain-Core/main.py
```

## 作业（配套练习）

### 任务描述

实现一个“新闻摘要链”：

1) 输入 `title`、`content`
2) 输出包含 3 条 bullet 的摘要
3) 要求支持批处理：一次输入 5 条新闻，输出 5 份摘要

### 评分标准（100 分）

- 40 分：链路拆分清晰（Prompt / LLM / Parser）
- 30 分：支持批处理（`batch` 或等价实现）
- 30 分：输出格式稳定（始终 3 条 bullet）

### 参考答案（要点）

- 用 `ChatPromptTemplate` 定义输入字段与输出格式约束
- 用 `RunnableLambda` 写一个简单规则的 Mock LLM：按句号切分选取 3 句
- 用 `StrOutputParser` 统一输出

### 常见错误解析

- Prompt 没限制输出格式：导致摘要不稳定
- 把业务逻辑写进 Prompt：难以测试与复用
- 批处理用 for 循环也可，但要保证输入/输出契约一致

