# 12 - Skills：把“可复用能力包”做成可组合的模块

## 学习目标

- 理解 Skill 的定位：比 Tool 更高层的“能力包”（路由 + 策略 + 工具集合 + 输出格式）
- 学会把 Agent 的复杂性拆解：多个 Skills + 一个 Router/Orchestrator
- 能实现一个本地技能注册表（Skill registry），并用测试验证路由与输出稳定性

## 前置知识

- 已完成 [11-Agents](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/11-Agents/README.md)
- 了解工具调用的 schema 校验与审计日志

## 关键概念解释

- Tool：单一原子能力（函数），输入/输出应尽量纯粹、可测试
- Skill：面向任务的能力包，通常包含：
  - 路由条件（什么时候用它）
  - Prompt/输出契约（稳定产出）
  - 一个或多个工具（可组合）
  - 风险控制策略（步数、超时、拒答）
- Orchestrator：把问题路由到 Skill，管理跨 Skill 的状态与审计

## 代码示例

本章实现一个最小 Skill Agent：

- Skills：
  - `math_skill`：处理算术表达式
  - `date_skill`：处理日期差
  - `kb_skill`：处理概念解释（内置知识库）
- Router：按规则选择 skill（可扩展为模型路由/向量路由）

### 运行说明

```bash
source .venv/bin/activate
python 12-Skills/main.py
```

## 作业（配套练习）

### 任务描述

1) 新增一个 `rag_skill`：输入问题，从本地 `docs/` 目录检索片段并回答（可先用简单关键词检索）  
2) 给 Router 增加优先级与回退：`rag_skill` 命中不足则回退到 `kb_skill`  
3) 写 5 条测试用例：验证路由是否选择正确的 skill

### 评分标准（100 分）

- 40 分：新增 skill 可运行（能处理至少 3 条问题）
- 30 分：路由策略正确（优先级与回退符合预期）
- 30 分：测试可回归（固定输入稳定输出/稳定路由）

### 常见错误解析

- 把所有逻辑都写进一个 Skill：会变成新的“大泥球”
- Router 没有回退：命中失败就无法答复
- 没有输出契约：上层难以消费（尤其是多 skill 编排时）

