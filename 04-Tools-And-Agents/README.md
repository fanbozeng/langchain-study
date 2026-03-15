# 04 - 工具与 Agent 基础：工具调用、记忆与路由

## 学习目标

- 理解“工具调用”与“Agent”的区别：链是确定性流程，Agent 是循环决策
- 能定义工具（输入/输出契约），并在 Agent 循环中执行工具与写入观察（observation）
- 学会最小化风险：限制步骤数、输出格式、超时与失败策略

## 前置知识

- 已完成 [01-LangChain-Core](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/01-LangChain-Core/README.md)
- 建议完成 [03-RAG-Basics](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/03-RAG-Basics/README.md)

## 参考资料

- Tools：https://python.langchain.com/docs/concepts/tools/
- Agents：https://python.langchain.com/docs/concepts/agents/

## 关键概念解释

- Tool：受控能力（函数），具备清晰输入/输出；尽量纯函数、可测试
- Agent loop：Plan → Act(tool) → Observe → Repeat → Final
- 记忆（Memory）：把关键上下文写入 state/scratchpad（此模块用文本 scratchpad 演示）
- 风险控制：步数上限、工具白名单、输入校验、失败回退

## 代码示例

本模块用 Mock LLM 演示一个“可离线跑通”的工具 Agent：

- 工具：`calc(expression)`、`kb_search(query)`
- 决策输出固定格式：
  - `TOOL: <name> | <json>`
  - `FINAL: <answer>`

### 依赖清单

- 见项目根目录 [requirements.txt](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/requirements.txt)

### 运行说明

```bash
source .venv/bin/activate
python 04-Tools-And-Agents/main.py
```

## 作业（配套练习）

### 任务描述

1) 新增一个工具 `date_diff(date1, date2)`，计算相差天数（YYYY-MM-DD）  
2) 修改 Agent：当用户问“距离某日期还有多少天”时自动调用该工具  
3) 增加安全校验：expression 只允许 `0-9 +-*()/ .`，否则拒绝执行

### 评分标准（100 分）

- 40 分：工具实现正确（边界日期、闰年不要求但加分）
- 30 分：Agent 能正确路由到工具
- 30 分：安全校验有效（非法输入不会进入 eval）

### 参考答案（要点）

- `datetime.date.fromisoformat` 解析日期
- 路由策略先用简单规则（关键词/正则）即可
- 表达式校验用白名单字符 + 长度限制

### 常见错误解析

- 直接 `eval` 不做校验：安全风险
- 工具返回格式不稳定：导致 Agent 解析失败
- 无限循环：忘记设置 max_steps 或忘记进入 FINAL
