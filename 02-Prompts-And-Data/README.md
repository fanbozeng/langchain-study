# 02 - Prompts 与数据：文档、分段、结构化输出

## 学习目标

- 设计“可控输出”的 Prompt：把不确定性降到可接受范围
- 使用 Pydantic 定义输出契约（schema-first）
- 掌握文档对象、metadata、分段（chunking）的基本思路，为 RAG 做准备

## 前置知识

- Python 基础 + 字符串处理
- 了解 JSON
- 已完成 [01-LangChain-Core](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/01-LangChain-Core/README.md)

## 参考资料

- Prompt 设计：https://python.langchain.com/docs/concepts/prompt_templates/
- 结构化输出：https://python.langchain.com/docs/concepts/structured_outputs/
- 文档与分段：https://python.langchain.com/docs/concepts/text_splitters/

## 关键概念解释

- 输出契约：用 schema 约束“模型应该输出什么”，减少解析失败
- 结构化输出两种路线：
  - 模型原生 JSON / function calling（更强，但依赖具体提供商）
  - 文本 JSON + 解析（更通用，可离线练习）
- Chunking：把长文切成可检索/可输入的片段，配合 metadata 保留来源

## 代码示例

本模块用 Mock LLM 演示“结构化抽取链”：

- 输入一段客服对话
- 输出一个 `SupportTicket`（包含用户、问题、优先级、标签）

### 依赖清单

- 见项目根目录 [requirements.txt](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/requirements.txt)

### 运行说明

```bash
source .venv/bin/activate
python 02-Prompts-And-Data/main.py
```

## 作业（配套练习）

### 任务描述

把示例改造成“会议纪要抽取器”：

1) 输入会议记录文本
2) 输出 `MeetingMinutes`：议题列表、决策、待办（owner + due_date）
3) 要求解析失败时给出可读错误，并输出原始模型文本方便排查

### 评分标准（100 分）

- 40 分：schema 设计合理（字段清晰、类型正确）
- 30 分：解析稳定（对缺字段/格式错有处理）
- 30 分：可观测（错误信息清晰，能定位失败原因）

### 参考答案（要点）

- 用 Pydantic model 定义结构
- Mock LLM 先返回 JSON 字符串（可用规则生成）
- 解析函数负责：`json.loads` → `model_validate`，失败时抛出带上下文的异常

### 常见错误解析

- 直接 `eval` JSON：安全风险且不稳
- schema 过度复杂：先做最小可用，再迭代字段
- 不保留原始输出：排错困难

