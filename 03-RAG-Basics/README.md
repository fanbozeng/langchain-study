# 03 - RAG 基础：检索、引用与评测

## 学习目标

- 理解 RAG 的端到端链路：Ingest → Index → Retrieve → Generate → Cite/Eval
- 掌握“可离线跑通”的检索原型（便于先理解机制再换向量库）
- 学会给回答加引用，并用最小评测脚本做回归验证

## 前置知识

- 已完成 [01-LangChain-Core](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/01-LangChain-Core/README.md)
- 已完成 [02-Prompts-And-Data](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/02-Prompts-And-Data/README.md)

## 参考资料

- RAG 概念：https://python.langchain.com/docs/concepts/rag/
- Retrievers：https://python.langchain.com/docs/concepts/retrievers/
- Document：https://python.langchain.com/docs/concepts/documents/

## 关键概念解释

- Index（索引）：把原始文档变成可检索结构（chunks + embeddings + store）
- Retriever（检索器）：给问题，返回最相关的文档片段（带 score/metadata）
- 引用（citation）：回答中标注来源，降低幻觉风险并便于审计
- 评测（eval）：用固定测试集做回归，防止改 Prompt/检索后悄悄变差

## 代码示例

本模块不依赖外部向量库，使用“哈希嵌入 + 余弦相似度”实现一个可运行的最小 RAG：

- 数据：内置 3 篇小文档（带 source 元信息）
- 检索：Top-k 相似度检索
- 生成：Mock LLM 把证据拼成回答，并输出引用列表

### 依赖清单

- 见项目根目录 [requirements.txt](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/requirements.txt)

### 运行说明

```bash
source .venv/bin/activate
python 03-RAG-Basics/main.py
```

## 作业（配套练习）

### 任务描述

1) 把内置语料替换成你自己的 5 篇文档（每篇 200-500 字）  
2) 增加一个“拒答”策略：检索最高分低于阈值时，回答“我不知道，并给出下一步建议”  
3) 写一个最小评测集：至少 10 个 Q/A（期望包含引用来源），并在脚本里跑通

### 评分标准（100 分）

- 30 分：自定义语料可检索，回答可引用来源
- 40 分：拒答策略正确（阈值可配置，行为可预测）
- 30 分：评测集可执行（固定输入得到可比对输出）

### 参考答案（要点）

- 阈值：从分数分布观察一个合理初值（如 0.20-0.35），再调参
- 评测：先做“包含期望引用 source”的断言，再逐步升级到更严格指标

### 常见错误解析

- 只看生成效果不看检索：很多问题来自“取错证据”
- 没有引用：无法审计，线上风险高
- 评测不固定：每次结果变化，无法回归

