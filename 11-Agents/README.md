# 11 - Agent：从“链”到“循环决策系统”的工程化落地

## 学习目标

- 看透 Agent 的本质：一个受控的决策循环（Plan/Act/Observe/Repeat/Final）
- 掌握 Agent 的稳定性要点：步数上限、错误回退、审计日志、可观测与安全边界
- 能写出一个离线可运行的 Agent 执行器，并把它迁移到 LangChain/LangGraph/Java 框架

## 前置知识

- 已完成 [10-Function-Calling](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/10-Function-Calling/README.md)
- 了解工具调用与 schema 校验

## 参考资料

- ReAct / Tool-using agents 的相关论文与实现（理解“思考-行动-观察”循环）

## 关键概念解释

- Planner：决定下一步做什么（调用工具/直接回答/请求澄清）
- Executor：执行工具，并把 observation 写回状态
- Memory/State：对话历史、工具结果、控制变量（如 attempts/max_steps）
- Guardrails：工具白名单、参数校验、敏感操作拒绝、超时与并发限制

## 代码示例

本章用 Mock LLM 演示一个最小 Agent：

- 支持工具：`calc`、`date_diff`
- 通过 function-calling 风格 JSON 产出“意图”
- 执行器负责校验/执行/记录审计

### 运行说明

```bash
source .venv/bin/activate
python 11-Agents/main.py
```

## 作业（配套练习）

### 任务描述

1) 新增一个工具 `kb_search(query)`（内置字典即可）  
2) 加入“策略层”：当用户问题包含 `RAG` 或 `LangGraph` 时优先走 `kb_search`  
3) 加入“反思”步骤：当工具报错时，最多自动修复 1 次（例如清理表达式非法字符）

### 评分标准（100 分）

- 30 分：新增工具可用（schema + handler + 路由）
- 40 分：策略层有效（至少 3 个用例覆盖）
- 30 分：反思修复有效且有上限（不会无限循环）

### 常见错误解析

- 无最大步数：Agent 容易无限循环
- 不记录审计：无法定位“模型决策错”还是“工具实现错”
- 让工具异常直接崩溃：应当转为可处理的 observation，并路由到 fallback

