# 常见问题排查手册（FAQ）

## 1) 安装依赖失败 / 版本冲突

- 现象：`pip install -r requirements.txt` 报依赖冲突
- 处理：
  - 先升级 pip：`python -m pip install -U pip`
  - 清理后重装：删除 `.venv`，重新执行 `scripts/bootstrap.sh`
  - 如果你在企业网络：设置代理或使用镜像源

## 2) Notebook 启动后内核找不到

- 处理：
  - 重新注册内核：`python -m ipykernel install --user --name langchainorgraph-learn`
  - 确认在虚拟环境内运行：`which python`

## 3) 示例脚本运行时报 `ModuleNotFoundError: langchain_*`

- 原因：没有在当前解释器环境安装依赖
- 处理：
  - 激活环境：`source .venv/bin/activate`
  - 再运行：`python 01-LangChain-Core/main.py`

## 4) 不想配置任何 API Key，也希望能跑通

- 说明：课程示例默认使用“可离线运行的 Mock LLM”，用于练习链路与工作流
- 你可以在后续模块把 Mock 节点替换为真实模型（OpenAI/Anthropic/本地模型等）

## 5) Docker 里跑 Notebook 访问不了

- 处理：
  - 用 `http://localhost:8888/` 访问
  - 确认端口映射：`8888:8888`
  - macOS 上如果端口被占用，修改 compose 端口映射

## 6) 运行时出现 `NotOpenSSLWarning`（urllib3 + LibreSSL）

- 现象：终端出现类似 `urllib3 v2 only supports OpenSSL 1.1.1+ ... LibreSSL ...`
- 说明：这是依赖栈对 SSL 实现的提示，通常不影响本课程离线示例运行
- 处理（可选）：
  - 使用带 OpenSSL 的 Python（如 python.org 安装包或通过 pyenv 安装）
  - 或忽略该 warning，继续学习（不影响示例链路/工作流理解）
