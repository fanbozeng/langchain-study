# 05 - LangGraph 入门：StateGraph 与工作流编排

## 学习目标

- 理解 LangGraph 的核心抽象：State、Node、Edge、条件分支
- 会用 `StateGraph` 把一个多步骤任务编排成可测试、可扩展的图
- 能用 state 传递中间结果，为后续“可恢复/可介入”的高级能力做准备

## 前置知识

- 已完成 [04-Tools-And-Agents](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/04-Tools-And-Agents/README.md)
- 了解 Python 字典或 TypedDict

## 参考资料

- LangGraph 入门：https://langchain-ai.github.io/langgraph/

## 关键概念解释

- State：贯穿整个图的“共享上下文”（输入、检索结果、决策、错误等）
- Node：接收 state，返回对 state 的增量更新
- Edge：定义节点执行顺序；条件边用于分支与循环
- 编排价值：把 Agent loop 从“隐式 while 循环”变成“显式图结构”

## 代码示例

本模块实现一个最小“问答工作流图”：

1) `route`：根据问题决定走知识库解释还是计算工具  
2) `do_tool`：执行工具得到 observation  
3) `respond`：生成最终回答  

### 依赖清单

- 见项目根目录 [requirements.txt](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/requirements.txt)

### 运行说明

```bash
source .venv/bin/activate
python 05-LangGraph-Intro/main.py
```

## 作业（配套练习）

### 任务描述

1) 在图里新增一个节点 `guardrails`：如果问题包含敏感词则直接拒答  
2) 把 `route` 从简单规则升级为“返回枚举决策”的结构化输出（可以继续用 Mock）  
3) 增加分支：当工具执行报错时走 `fallback` 节点给出下一步建议

### 评分标准（100 分）

- 30 分：新增节点与边正确，图可运行
- 40 分：错误分支正确触发（覆盖至少 2 种错误）
- 30 分：决策输出稳定（枚举值一致，便于扩展）

### 参考答案（要点）

- 条件边返回固定 label（如 `tool` / `direct` / `fallback`）
- 节点返回对 state 的增量更新，不要修改全局变量

### 常见错误解析

- 在节点内直接 print 代替返回：导致 state 丢失
- 条件边返回值不一致：图无法正确路由
- 把长逻辑堆在一个节点：难以测试与复用

