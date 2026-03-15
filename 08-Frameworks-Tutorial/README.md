# 08 - Spring AI / LangChain4j / LangChain / LangGraph 全面技术教程（看透不变原理）

本章目标：不靠“背 API”，而是抓住四个框架**不变的设计思想**——把 LLM 应用拆成可组合的计算图：**输入（Prompt/上下文）→ 模型（LLM 抽象）→ 结构化输出（Parser/Schema）→ 状态（Memory/State）→ 外部能力（Tools）→ 编排（Chain/Graph）**。

## 0. 你应该先记住的一句话

无论 Python 还是 Java、无论叫 Chain 还是 Graph，本质都是：  
**一个围绕“消息/文本 I/O 合约 + 状态传递 + 外部工具调用”的可组合执行引擎。**

你在不同框架里看到的差异，大多来自三件事：

1) 语言生态：Python 更偏函数式组合，Java 更偏接口/Builder/DI  
2) 运行时与工程化：Spring 生态天然自带配置、Bean、AOP、可观测、Web 层  
3) Agent 编排模型：LangGraph 把“循环/分支/恢复”显式化为状态机

## 1. 四框架的定位与核心抽象（先立地图）

| 框架 | 语言/生态 | 解决的核心问题 | “最核心”的抽象 |
|---|---|---|---|
| LangChain | Python | 快速组合 LLM 应用组件（Prompt/LLM/Parser/Retriever/Tool） | Runnable（可 invoke/batch/stream 的单元） + LCEL |
| LangGraph | 多语言（以 Python 最成熟） | 把 Agent/复杂工作流做成可控状态机（循环/分支/检查点） | StateGraph（节点/边/状态） |
| LangChain4j | Java | Java 生态的 LLM 组件化与 Agent/Tool 调用 | ChatLanguageModel + AiServices + Tool |
| Spring AI | Java + Spring | “Spring 风格”的 LLM 集成：配置化、依赖注入、可观测、企业工程落地 | ChatClient/ChatModel + Advisors + Spring Integration |

一句话总结：

- LangChain：**组件与组合**（让你快速拼出“可运行链路”）
- LangGraph：**编排与控制面**（让你把“Agent 的 while 循环”变成“可恢复的状态机图”）
- LangChain4j：**Java 组件化与工具调用友好**（把“模型 + 结构化输出 + Tool”放到 Java 工程里）
- Spring AI：**企业工程化集成**（配置、Bean、AOP、Observability、Web、Security 一套带走）

## 2. 不变核心设计思想：从底层原理看共同点与差异

下面五个主题是你需要“看透”的不变量。

### 2.1 LLM 抽象层设计（Provider 隔离 + I/O 合约）

不变点：

- 你永远在做同一件事：把某种输入（messages/text + parameters）变成输出（text/messages/structured）
- 关键是把“业务逻辑”与“模型提供商细节（OpenAI/Anthropic/本地模型）”解耦

典型分层（概念模型）：

- **业务层**：问答/抽取/Agent 决策
- **框架抽象层**：ChatModel/ChatLanguageModel/Runnable（统一接口）
- **Provider 适配层**：OpenAI/Anthropic/Ollama/Bedrock 等

差异点：

- LangChain（Python）倾向用 Runnable 组合出“数据流图”，强 composability  
- LangChain4j（Java）倾向用接口 + Builder（更符合 Java 习惯）  
- Spring AI 在抽象层外再包一层 Spring 风格的 client + 配置体系（properties/Bean）

### 2.2 Prompt 管理与模板化机制（Prompt = 程序的“输入 DSL”）

不变点：

- Prompt 不是字符串，而是**输入契约（input schema）+ 模板渲染 + 消息角色（system/user/assistant）**
- Prompt 需要版本化与可测试：同一输入应该得到可比较输出

差异点：

- LangChain：`ChatPromptTemplate`、message prompt、partial variables  
- LangChain4j：`PromptTemplate`（与 Java 资源文件、i18n、配置更好结合）  
- Spring AI：倾向把 prompt 作为资源/模板，与 Spring 的配置和资源加载贴合

### 2.3 Chain 的实现原理（函数式组合 vs 面向对象管道）

不变点：

- Chain 就是把多个步骤串起来：`step_i : A_i -> A_{i+1}`  
- 每个 step 需要具备：
  - 可单测（可替换为 fake）
  - 可观测（输入输出可追踪）
  - 可组合（输出能作为下一步输入）

LangChain（Python）LCEL 的核心：把每一步都变成 Runnable，通过 `|` 做组合，运行时统一走 `invoke/batch/stream`。

Java 世界的等价物：

- LangChain4j：更多通过 `AiServices` + tool/structured output，把“链”隐含在 service 调用里  
- Spring AI：常见把“链路”表达为一段可读的 client 调用或 pipeline（并通过 Advisor/AOP 插入横切能力）

### 2.4 Memory 管理机制（“状态”不是聊天记录这么简单）

不变点：

- Memory 的本质：**为下一次推理提供状态**  
- 状态可以是：
  - 对话历史（messages）
  - 任务上下文（facts、用户画像）
  - 中间产物（检索结果、工具 observation）
  - 控制变量（重试次数、路由决策）

差异点：

- LangChain：历史上有 Memory 组件，当前趋势更偏“显式传入 chat history / state”  
- LangGraph：把 Memory 直接升级为**State**（贯穿节点/边），并支持 checkpoint（可恢复）  
- LangChain4j：`ChatMemory`（如 window memory）与 service 绑定  
- Spring AI：通常用 Spring Bean + 存储实现 + AOP/Advisor，在工程里更自然地落地持久化

结论：当你需要“可恢复、可控循环、多分支”，Memory 会从“组件”升级为“状态机的一部分”，这就是 LangGraph 的强项。

### 2.5 Tools/Functions 调用协议（结构化 I/O + 安全边界）

不变点：

- Tool 调用本质是：模型输出一个**结构化意图**（tool_name + args schema），运行时执行，再把 observation 回注给模型或状态
- 关键设计点：
  - schema：输入参数的可验证结构（JSON Schema/Pydantic/Java bean）
  - sandbox：工具的权限边界（白名单、参数校验、超时）
  - loop control：最大步数、失败回退、重试策略

差异点：

- LangChain：Tool 是 Runnable/Tool abstraction，可配合 function calling  
- LangChain4j：`@Tool` 注解与 tool registry 更 Java 友好  
- Spring AI：更强调与 Spring 生态整合（Bean、配置、可观测、Web/DB 工具容易注入）
- LangGraph：工具调用只是图中的一个节点；重点是“调用失败如何路由/恢复”

## 3. 代码示例（四框架各给一套“可照搬骨架”）

说明：本仓库可直接运行 Python 示例（LangChain/LangGraph），Java 示例以“工程骨架代码块”形式给出，用于理解迁移与落地（你可以直接拷贝到你的 Maven/Gradle 项目）。

### 3.1 LangChain（Python）：LCEL 最小链（Prompt → LLM → Parser）

可运行文件：见 [langchain_demo.py](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/08-Frameworks-Tutorial/langchain_demo.py)

你应该关注的点：

- Prompt 渲染后不是 list，而是 `PromptValue`（要用 `to_messages()` 获取 messages）
- 每一步都可替换：先 Mock，后接真实模型

### 3.2 LangGraph：把 Agent loop 显式化为 StateGraph

可运行文件：见 [langgraph_demo.py](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/08-Frameworks-Tutorial/langgraph_demo.py)

你应该关注的点：

- 节点是“纯函数式”的：`State -> State patch`
- 条件边决定分支与循环；失败变成 state 中的 ERROR 字段

### 3.3 LangChain4j（Java）：模型抽象 + Tool 调用 + Memory（骨架）

#### Maven 依赖（示例）

```xml
<dependencies>
  <dependency>
    <groupId>dev.langchain4j</groupId>
    <artifactId>langchain4j</artifactId>
    <version>${langchain4j.version}</version>
  </dependency>
  <dependency>
    <groupId>dev.langchain4j</groupId>
    <artifactId>langchain4j-open-ai</artifactId>
    <version>${langchain4j.version}</version>
  </dependency>
</dependencies>
```

#### 典型用法：AiServices + @Tool

```java
import dev.langchain4j.model.openai.OpenAiChatModel;
import dev.langchain4j.service.AiServices;
import dev.langchain4j.memory.chat.MessageWindowChatMemory;
import dev.langchain4j.agent.tool.Tool;

public interface Assistant {
  String answer(String question);
}

public class CalculatorTools {
  @Tool("计算简单算术表达式")
  public String calc(String expression) {
    // 实战里要做白名单校验与超时控制，避免任意执行
    return String.valueOf(new javax.script.ScriptEngineManager()
      .getEngineByName("JavaScript").eval(expression));
  }
}

public class Demo {
  public static void main(String[] args) {
    var model = OpenAiChatModel.builder()
      .apiKey(System.getenv("OPENAI_API_KEY"))
      .modelName("gpt-4.1-mini")
      .build();

    var memory = MessageWindowChatMemory.withMaxMessages(20);

    Assistant assistant = AiServices.builder(Assistant.class)
      .chatLanguageModel(model)
      .chatMemory(memory)
      .tools(new CalculatorTools())
      .build();

    System.out.println(assistant.answer("请计算 12*(3+4)"));
  }
}
```

错误处理与性能要点：

- 模型调用要设置超时/重试（429/5xx）
- Tool 必须做参数校验与“可观测的失败”（返回错误对象而不是抛裸异常）
- 避免每次请求都新建 model client（复用单例/Bean）

### 3.4 Spring AI（Java + Spring）：工程化集成（骨架）

#### 依赖与配置（示例）

Spring AI 典型优势是：把模型、向量库、工具都当成可注入的组件，并与配置体系绑定。

```yaml
spring:
  ai:
    openai:
      api-key: ${OPENAI_API_KEY}
      chat:
        options:
          model: gpt-4.1-mini
          temperature: 0.2
```

#### 典型用法：ChatClient + Prompt

```java
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.stereotype.Service;

@Service
public class QaService {
  private final ChatClient chatClient;

  public QaService(ChatClient chatClient) {
    this.chatClient = chatClient;
  }

  public String ask(String question) {
    return chatClient.prompt()
      .system("你是一个严谨的问答助手，只在不确定时明确说不知道。")
      .user(question)
      .call()
      .content();
  }
}
```

工具调用（思路）：

- 把工具实现为 Bean（服务/仓储/HTTP client）
- 给工具定义明确输入（DTO）与输出（DTO）
- 通过框架的 function-calling 机制把 tool schema 暴露给模型（具体 API 随版本略有变化）

错误处理与性能要点：

- 用 Spring 生态的重试/限流/熔断（Resilience4j 等）包裹模型调用
- 对 Prompt/检索/工具调用做结构化日志（request_id + trace）
- 通过配置切换 provider（OpenAI ↔ 本地模型）而不改业务代码

## 4. 跨语言实现差异：为什么概念一致但写法不同？

### 4.1 “同一件事”的不同表达方式

- Python（LangChain/LangGraph）：偏数据流/函数式组合  
  - 优点：组合表达简洁，适合快速迭代与实验  
  - 风险：不小心就把“隐式状态/隐式副作用”写进函数

- Java（LangChain4j/Spring AI）：偏接口/Builder/DI  
  - 优点：工程化边界更清晰，适合团队协作与可维护性  
  - 风险：抽象层多时，初学者容易只记 API 而忽略核心 I/O 合约

### 4.2 “Chain vs Graph”的本质区别

- Chain：线性管道为主，循环/分支通常靠 if/while 隐式表达  
- Graph（LangGraph）：循环/分支/恢复是“一等公民”，状态显式、可回放、可检查点

当你遇到：

- 多轮工具调用
- 需要人类介入（HITL）
- 失败重试/降级分支复杂
- 需要可恢复执行（断点续跑）

Graph 往往会比“裸 while 循环”更稳。

## 5. 学习路径（掌握不变原理，而不是 API）

- 第 1 阶段：I/O 合约与可组合思维  
  - Prompt（输入 schema）→ Model（LLM 抽象）→ Parser（输出 schema）
- 第 2 阶段：RAG 的两条主线  
  - 检索质量（chunk/embedding/retriever/re-rank）  
  - 生成质量（引用、拒答、评测）
- 第 3 阶段：工具调用与风险控制  
  - schema 校验、白名单、超时、最大步数、可观测
- 第 4 阶段：编排升级（从 Chain 到 Graph）  
  - 状态机：分支、循环、重试、fallback、checkpoint
- 第 5 阶段：产品化  
  - 配置化、缓存、并发、日志/指标/Tracing、评测回归

## 6. 选型与迁移策略（案例）

### 案例 A：企业内部知识库问答（RAG）

- 你只需要稳定的 RAG API：Spring AI / LangChain4j 更贴近企业落地（配置、Web、依赖注入）
- 你需要快速试验检索策略：LangChain（Python）迭代更快
- 你需要复杂多步流程（检索→规划→工具→审核→回写）：LangGraph 更合适

迁移建议：

- 先把核心“RAG pipeline”抽象成语言无关的阶段：Ingest / Retrieve / Generate / Cite / Eval  
- Python 原型验证后，在 Java 端按同样阶段拆服务（RetrieverService、PromptService、ToolService）

### 案例 B：智能代理（多工具 + 循环 + 可恢复）

- LangGraph 优先：把循环与失败路径显式化，并为 checkpoint 预留扩展点  
- Java 侧：LangChain4j/Spring AI 可以做“工具层 + 业务层”，把编排放到更可控的工作流引擎/状态机里（或接 LangGraph 的理念复刻）

## 7. 测试用例与验证方法（保证理解正确）

你要测试的不是“模型回答像不像人”，而是以下**可验证的不变量**：

- Prompt 渲染：输入→模板→messages 是否正确
- Tool schema：tool_name/args 是否能被严格校验
- Chain/Graph：给定 fake model 输出时，流程是否走对分支
- RAG：给定固定语料与固定检索算法时，引用来源是否正确

本章给了一个可运行的 smoke tests：  
[tests_smoke.py](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/08-Frameworks-Tutorial/tests_smoke.py)

运行方式：

```bash
source .venv/bin/activate
python 08-Frameworks-Tutorial/tests_smoke.py
```

## 7.1 Java 可运行工程模板（Spring AI / LangChain4j）

位置： [08-Frameworks-Tutorial/java](file:///Users/caobenhui/Documents/trae_projects/langchainorgraph-learn/08-Frameworks-Tutorial/java)

本模板特点：

- 自带 Gradle 一键启动脚本（无需预装 gradle/maven）
- 默认使用 Fake 模型，无需任何 API Key 也能跑通 `run` 和 `test`
- 你只要把 Fake 模型替换成真实模型 Bean/实现，即可接入 OpenAI/本地模型等

运行命令：

```bash
cd 08-Frameworks-Tutorial/java
bash gradle-bootstrap.sh test
bash gradle-bootstrap.sh :spring-ai-demo:run
bash gradle-bootstrap.sh :langchain4j-demo:run
```

## 8. 本章作业（建议）

1) 用 LangChain 把 03 模块的 RAG 改造成“结构化引用输出”（JSON）  
2) 用 LangGraph 把 04 模块的 Agent while 循环改成 StateGraph（含失败分支与重试）  
3) 把同一套 tool schema 写成 Java DTO，并在 LangChain4j/Spring AI 中复用
