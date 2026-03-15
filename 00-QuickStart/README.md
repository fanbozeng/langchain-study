# 00 - 快速上手与环境一键配置

## 学习目标

- 一键完成本地开发环境（venv + 依赖 + Notebook 内核）
- 用 Docker 启动同样的环境，保证“可复现”
- 跑通第一个 LCEL 示例链（离线 Mock LLM，无需 API Key）

## 前置知识

- 会使用终端与基础 Python（建议 3.10+）
- 了解虚拟环境（venv）概念即可

## 参考资料

- LangChain 文档：https://python.langchain.com/
- LangGraph 文档：https://langchain-ai.github.io/langgraph/
- Docker 官方文档：https://docs.docker.com/

## 关键概念解释

- 可复现环境：同一份依赖、同一份运行方式，任何机器上都能跑通
- Mock LLM：用可控的函数模拟模型输出，便于学习链路与调试，不依赖外部 API
- Notebook 内核：Jupyter 选择的 Python 运行环境

## 运行说明

### 方式 A：本地一键配置（推荐）

在项目根目录执行：

```bash
bash scripts/bootstrap.sh
source .venv/bin/activate
python 00-QuickStart/main.py
```

### 方式 B：Docker 一键启动

```bash
cd docker
docker compose up --build
```

打开：http://localhost:8888/ ，进入 [notebooks/00_quickstart.ipynb](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/notebooks/00_quickstart.ipynb)

## 作业（配套练习）

### 任务描述

1) 用本地方式跑通 `00-QuickStart/main.py`  
2) 用 Docker 跑通 Notebook，并截图保存运行结果  
3) 把 `mock_llm` 改造成：根据输入 topic 输出 3 条不同要点（不要写死）

### 评分标准（100 分）

- 30 分：本地脚本运行成功（无报错，有输出）
- 30 分：Docker Notebook 运行成功（能看到输出）
- 40 分：`mock_llm` 能根据不同 topic 生成不同结果（至少 3 组测试）

### 参考答案（要点）

- 本地：确保先 `source .venv/bin/activate` 再运行
- Docker：端口映射为 `8888:8888`，浏览器访问 `localhost:8888`
- `mock_llm`：可用简单规则（关键词 → 模板）或哈希/随机种子生成差异点

### 常见错误解析

- `ModuleNotFoundError`：未激活 venv 或依赖未安装
- Notebook 找不到内核：未执行 `ipykernel install` 或 Jupyter 不在 venv 内
- Docker 访问不了：端口冲突/未映射/容器未启动成功（看 compose 日志）

