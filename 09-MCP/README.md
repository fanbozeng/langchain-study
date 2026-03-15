# 09 - MCP（Model Context Protocol）：把工具与上下文“标准化接入”给模型

## 学习目标

- 理解 MCP 的核心价值：用统一协议把工具/资源/提示模板暴露给模型（或 Agent）
- 掌握 MCP 的基本交互：初始化、能力声明、列出工具、调用工具、错误返回
- 学会把 MCP 看成“工具层的 RPC + schema 合约”，并能用本地 Mock 跑通

## 前置知识

- Python 基础（函数、字典、异常）
- 了解 JSON 的基本结构
- 建议完成 [04-Tools-And-Agents](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/04-Tools-And-Agents/README.md)

## 参考资料

- MCP（Model Context Protocol）相关资料：建议阅读官方协议与示例实现（协议以 JSON-RPC/stdio 等为常见传输方式）

## 关键概念解释

- MCP Server：暴露能力的一方（工具/资源/提示模板等）
- MCP Client：消费能力的一方（Agent/应用/IDE/模型代理等）
- Tool：可调用能力，必须有清晰输入参数与输出结构
- Schema 合约：工具入参的结构化约束（否则“调用”不可验证）
- 传输与协议分离：协议定义“消息长什么样”，传输可以是 stdio、HTTP、WebSocket 等

## 本章用“最小 MCP”跑通什么

为了脱离具体 SDK，本章实现一个最小但可用的 MCP 协议子集（JSON-RPC 2.0 风格）：

- `initialize`：客户端与服务端握手，交换能力
- `tools/list`：列出可用工具（含参数 schema）
- `tools/call`：调用工具（服务端校验参数，返回结果或错误）

示例完全离线可运行，无需 API Key。

## 代码示例

### 依赖清单

- 见项目根目录 [requirements.txt](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/requirements.txt)

### 运行说明

```bash
source .venv/bin/activate
python 09-MCP/main.py
```

你会看到：

- 初始化成功
- 工具清单返回
- 正确调用与错误调用（参数缺失/类型不匹配）的对比输出

## 作业（配套练习）

### 任务描述

1) 新增一个工具 `date_diff`：入参 `date1/date2`（YYYY-MM-DD），输出相差天数  
2) 为 `tools/call` 增加错误分类：`INVALID_PARAMS` 与 `TOOL_NOT_FOUND` 返回不同错误码  
3) 增加一个最小客户端重试策略：当错误码为 `TRANSIENT` 时重试最多 2 次

### 评分标准（100 分）

- 40 分：`date_diff` 正确（包含至少 3 个用例）
- 40 分：错误码分类正确（能区分“参数错/找不到工具/临时错误”）
- 20 分：重试策略正确（不会无限重试，有上限）

### 参考答案（要点）

- `datetime.date.fromisoformat` 解析日期，返回 `abs((d2-d1).days)`
- JSON-RPC error 推荐包含：code、message、data（data 可带字段级错误）
- 重试只对明确的可重试错误生效，其他直接失败

### 常见错误解析

- 不做 schema 校验：客户端无法稳定调用，Agent 会“撞墙”
- 把异常栈直接返回给客户端：泄露内部实现，且不利于稳定处理
- 没有 id 关联：并发请求时无法匹配响应

