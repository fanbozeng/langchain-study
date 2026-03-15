# LangChain / LangGraph 4-6 周系统实战课

目标：在 4-6 周内具备独立开发 LLM 应用能力（RAG 问答系统 + Agent 工作流 + 可部署服务）。

学习路径优先级：**先 LangChain 基础（组件与链）→ 再 LangGraph（工作流编排与状态机）**。

## 课程结构（模块化递进）

建议节奏：每周 2-3 个晚间 + 1 个半天；每个模块 4-8 小时。

| 模块 | 主题 | 预计耗时 | 阶段产出（验收） |
|---|---|---:|---|
| 00 | 快速上手与环境一键配置 | 2-3h | 本地/Docker 运行示例脚本与 Notebook |
| 01 | 核心概念与 LCEL（表达式语言） | 6-8h | 用 LCEL 组合 Prompt→模型→解析器 |
| 02 | 数据与提示工程：文档、分段、结构化输出 | 6-8h | 结构化抽取链 + 可复用 Prompt 模板库 |
| 03 | RAG 基础：检索、重排、引用与评测 | 8-10h | 可运行的 RAG 问答（带引用与简单评测） |
| 04 | 工具与 Agent 基础：工具调用、记忆、路由 | 6-8h | 工具驱动的任务 Agent（可控、可观测） |
| 05 | LangGraph 入门：StateGraph、节点、边、检查点 | 6-8h | 一个可恢复的多步骤工作流 |
| 06 | LangGraph 高级：人类介入、子图、并发与容错 | 8-10h | 一个可扩展的 Agent 工作流（含 HITL） |
| 07 | 综合实战：可部署的 RAG + Agent 产品化 | 10-14h | API 服务 + 监控/日志 + Docker 一键启动 |
| 08 | 多框架原理贯通：Spring AI / LangChain4j / LangChain / LangGraph | 6-10h | 能跨语言迁移同一套设计模式 |
| 09 | MCP：标准化工具与上下文接入 | 4-6h | 实现最小 MCP（list/call）并跑通 |
| 10 | Function Calling：结构化意图与安全执行 | 4-6h | 实现 function-calling 执行器（含校验/错误） |
| 11 | Agent：循环决策系统的工程化 | 6-8h | 实现可控 Agent loop（含审计与上限） |
| 12 | Skills：可复用能力包与路由 | 4-6h | 构建 skill registry + 任务路由与回退 |

## 如何开始

- 本地一键配置：见 [scripts/bootstrap.sh](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/scripts/bootstrap.sh)
- Docker 容器化：见 [docker/Dockerfile](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/docker/Dockerfile) 与 [docker/docker-compose.yml](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/docker/docker-compose.yml)
- Notebook 教程：见 [notebooks/00_quickstart.ipynb](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/notebooks/00_quickstart.ipynb)
- 常见问题排查：见 [FAQ.md](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/FAQ.md)

## 阶段检查点（Checkpoint）

- Checkpoint A（第 1-2 周）：完成 01-02；能用 LCEL 写可复用链；掌握结构化输出与分段
- Checkpoint B（第 3 周）：完成 03；做出可运行 RAG（含引用、评测脚本）
- Checkpoint C（第 4-5 周）：完成 04-06；做出可恢复、可扩展的 Agent 工作流（含 HITL）
- Final（第 6 周可选）：完成 07；部署一个可对外提供 API 的综合应用

## 目录

- [00-QuickStart](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/00-QuickStart/README.md)
- [01-LangChain-Core](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/01-LangChain-Core/README.md)
- [02-Prompts-And-Data](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/02-Prompts-And-Data/README.md)
- [03-RAG-Basics](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/03-RAG-Basics/README.md)
- [04-Tools-And-Agents](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/04-Tools-And-Agents/README.md)
- [05-LangGraph-Intro](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/05-LangGraph-Intro/README.md)
- [06-LangGraph-Advanced](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/06-LangGraph-Advanced/README.md)
- [07-Capstone](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/07-Capstone/README.md)
- [08-Frameworks-Tutorial](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/08-Frameworks-Tutorial/README.md)
- [09-MCP](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/09-MCP/README.md)
- [10-Function-Calling](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/10-Function-Calling/README.md)
- [11-Agents](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/11-Agents/README.md)
- [12-Skills](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/12-Skills/README.md)
