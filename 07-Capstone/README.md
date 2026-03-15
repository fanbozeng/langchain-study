# 07 - 综合实战：可部署的 RAG + Agent 应用

## 学习目标

- 把前面模块能力整合成一个“可运行、可部署”的应用骨架
- 提供 API 接口（/ask, /agent），便于前端/集成调用
- 具备最小产品化要素：健康检查、可替换模型/检索、可回归测试入口

## 前置知识

- 已完成 [03-RAG-Basics](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/03-RAG-Basics/README.md)
- 已完成 [06-LangGraph-Advanced](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/06-LangGraph-Advanced/README.md)

## 参考资料

- FastAPI：https://fastapi.tiangolo.com/
- LangChain Concepts：https://python.langchain.com/docs/concepts/
- LangGraph：https://langchain-ai.github.io/langgraph/

## 关键概念解释

- 应用骨架：把“链/图”封装为可调用服务，便于上线与持续迭代
- 配置化：用环境变量切换实现（Mock → 真实模型/真实向量库）
- 回归入口：提供固定样例与 smoke test，防止改动引入退化

## 代码示例（API 服务）

接口：

- `GET /health`：健康检查
- `POST /ask`：RAG 问答（含引用）
- `POST /agent`：工具型 Agent（带步骤）

### 依赖清单

- 见项目根目录 [requirements.txt](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/requirements.txt)

### 运行说明（本地）

```bash
source .venv/bin/activate
python 07-Capstone/main.py
```

访问：

- http://localhost:8000/docs

### 运行说明（Docker）

```bash
cd docker
docker compose up --build
```

然后在容器内执行：

```bash
python 07-Capstone/main.py
```

## 成果验收标准（Final）

- RAG：对 10 条测试问题输出稳定，且每条回答带引用
- Agent：对 5 条工具任务可正确执行并返回 steps
- 部署：能在本地与 Docker 环境启动 API，并通过 /health

## 作业（配套练习）

### 任务描述

1) 把语料从内置列表改为从 `data/` 目录加载（支持 txt/markdown）  
2) 增加 `POST /eval`：对固定评测集跑一次并返回汇总指标（最小可用即可）  
3) 增加日志字段：每次请求返回 `request_id` 并在服务端输出同一个 id

### 评分标准（100 分）

- 40 分：可加载外部语料并参与检索
- 30 分：/eval 可运行并输出汇总结果
- 30 分：request_id 全链路可追踪（响应 + 日志一致）

### 参考答案（要点）

- 先做最小“包含期望引用 source”断言作为 eval
- request_id 用 `uuid.uuid4().hex` 生成并贯穿处理流程

### 常见错误解析

- /eval 每次随机：无法回归（需要固定输入与规则）
- 把业务逻辑写死在路由函数：难以测试（建议抽到函数/链/图）
- Docker 里启动 uvicorn 不暴露端口：需要确保容器端口与宿主映射

