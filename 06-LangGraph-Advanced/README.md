# 06 - LangGraph 高级：容错、分支、可恢复思维

## 学习目标

- 用图结构实现“可控的循环与重试”（retry / fallback）
- 把异常从“崩溃”变成“状态”，并显式路由到补救节点
- 形成产品化思维：可观测、可控、可回放（后续可接入检查点/存储）

## 前置知识

- 已完成 [05-LangGraph-Intro](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/05-LangGraph-Intro/README.md)

## 参考资料

- LangGraph 高级用法与模式：https://langchain-ai.github.io/langgraph/

## 关键概念解释

- 错误即状态：把异常信息写进 state，而不是直接抛出让流程中断
- 可控重试：通过条件边实现循环，并用计数器限制上限
- Fallback：当恢复失败时，给用户下一步建议（而不是沉默/崩溃）

## 代码示例

本模块实现一个“带重试与修复”的工具工作流：

1) `route`：抽取表达式  
2) `do_tool`：执行计算（可能失败）  
3) `repair`：当失败时尝试修复表达式（最多 2 次）  
4) `respond`：返回结果或建议  

### 依赖清单

- 见项目根目录 [requirements.txt](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/requirements.txt)

### 运行说明

```bash
source .venv/bin/activate
python 06-LangGraph-Advanced/main.py
```

## 作业（配套练习）

### 任务描述

1) 新增 `human_review` 节点：当修复 2 次仍失败时，把问题交给人类输入 `fixed_expression` 再继续  
2) 增加“审计日志”：把每次尝试的 expression 与错误写入 state 的列表字段 `audit`  
3) 写 3 个失败用例，确保都不会无限循环

### 评分标准（100 分）

- 40 分：人类介入分支正确（缺少输入时能提示需要人工）
- 30 分：审计日志完整（可复盘每次尝试）
- 30 分：无无限循环（重试上限严格生效）

### 参考答案（要点）

- `audit.append({...})` 记录每次尝试与结果
- 条件边按 `attempts` 与 `observation` 决策，确保有明确终点

### 常见错误解析

- 在节点里 `raise` 直接中断：会让工作流不可控
- 条件边写错 label：导致走不到 fallback
- 忘记增加 attempts：造成无限循环

