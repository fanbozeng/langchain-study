# 10 - Function Calling：把“意图”变成可验证的结构化调用

## 学习目标

- 从底层理解 function calling：模型输出结构化意图（name + args），运行时做校验与执行
- 掌握“协议层”的必备要素：schema、路由、错误分类、观测与安全边界
- 能写出一个离线可跑通的 function-calling 执行器（可迁移到 OpenAI/Anthropic/本地模型）

## 前置知识

- Python 基础 + 异常处理
- 了解 JSON
- 建议完成 [09-MCP](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/09-MCP/README.md)

## 参考资料

- 各模型提供商的 function/tool calling 文档（不同厂商字段略有差异，但核心不变）

## 关键概念解释

- 意图（Intent）：模型“想调用哪个工具、用什么参数”
- 参数 schema：用 Pydantic/JSON Schema/Java DTO 验证参数结构与类型
- 分发器（Dispatcher）：把 name → handler，并在执行前做校验与鉴权
- 安全边界：白名单工具、参数白名单、超时与重试、最大步数

## 本章核心结论（不变原理）

function calling 是一个两段式系统：

1) 模型输出“结构化意图”（不执行）  
2) 运行时校验并执行（可观测、可控制、可回退）

如果你只学会一件事：**永远不要直接信任模型输出，必须走 schema 校验与工具白名单。**

## 代码示例

### 依赖清单

- 见项目根目录 [requirements.txt](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/requirements.txt)

### 运行说明

```bash
source .venv/bin/activate
python 10-Function-Calling/main.py
```

示例会演示：

- 正常 tool call
- 参数缺失/类型错误的校验失败
- 不允许的工具名被拒绝

## 作业（配套练习）

### 任务描述

1) 新增一个工具 `lookup_stock(symbol)`，返回一个 mock 价格  
2) 增加“策略层”：当同一工具连续失败 2 次，强制输出 FINAL 并建议用户修正输入  
3) 增加审计字段：记录每次 tool call 的 name、args、结果/错误

### 评分标准（100 分）

- 40 分：新工具可用（schema + handler + 路由正确）
- 40 分：失败策略正确（不会无限循环，能终止）
- 20 分：审计日志完整（可复盘）

### 常见错误解析

- 把模型输出当作代码执行：安全风险
- 不区分“可重试/不可重试”：要么过度重试，要么过早失败
- 不记录审计信息：出了问题无法定位是“模型意图错”还是“工具执行错”

