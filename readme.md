# DocMind – 从十年 Java 到智能体开发：企业级文档智能助手
课程地址：https://blog.csdn.net/qq_27031301/category_13188659.html

**DocMind** 是一套从零构建的生产级智能体实战项目，目标是**一次性吃透 2026 年主流 Python 智能体技术栈**。  
当前版本 **V1.5** 已完成基础 RAG + 简单 Agent，后续将持续演进到 V4.0 生产级自愈系统。

> 📖 本项目同步发布于系列课程：《从十年 Java 到智能体开发：我的全套 Python 智能体实战课程》  
> 专为传统后端（Java/C++/Go）开发者转型 AI 应用而设计，每一行代码都可运行、可演示。

---

## 📌 为什么做这个系列？

我是一名写了十年 Java 的后端工程师，去年开始全力转型 AI 智能体开发。  
Java 给我的是严谨的工程思维、类型安全、设计模式和企业级架构能力；Python 生态则带来了 LLM、向量检索、Agent 编排的无限可能。

但转型路上最大的痛苦是：**技术点太散、碎片化严重**。  
今天看一个 RAG 教程，明天学一个 LangGraph 示例，后天又冒出 MCP 协议……很难拼凑出一套“从零到生产”的完整地图。

所以我决定，把自己踩过的坑、梳理的路径、实战的代码，全部开源成一套系统课程。  
目标不是“炫技”，而是让你跟我一样，**用最短的时间建立完整的技术视图**，并且每一行代码都可运行、可演示。

---

## 🎯 我们要构建什么？

**DocMind —— 企业智能文档分析助手**

- 📄 上传 PDF / Word / Excel，自动解析并构建知识库
- 💬 基于文档内容的多轮问答、总结、对比分析
- 📊 自然语言查询企业 PostgreSQL 数据库，自动生成报表
- 🤖 自主规划复杂任务（如“对比三份财报的营收趋势，并生成 PPT 要点”）
- 🧠 多智能体协作：研究员负责检索，分析员负责推理，报告员负责输出

整套系统将从 **V1.0** 的“基础问答”逐步演进到 **V4.0** 的“生产级自愈系统”，每个版本都对应明确的业务场景和技术挑战。

---

## 🗺 版本演进规划（覆盖 40+ 热门技术）

| 版本 | 核心目标 | 技术亮点 |
|------|---------|----------|
| **V1.0** 基础 RAG | 跑通文档上传 → 解析 → 检索 → 生成 | LangChain + LlamaIndex + PDF 解析 + 向量检索 + Pydantic |
| **V2.0** Agent 化 | 赋予自主规划与工具调用能力 | LangGraph + ReAct + Function Call + MCP 协议 + Text-to-SQL + PostgreSQL |
| **V3.0** 高级 RAG + 多智能体 | 提升检索质量，引入角色协作 | HyDE + MultiQuery + Sub‑question + RRF + Rerank + BM25 + 意图路由 + 策略路由 + CrewAI 多智能体 |
| **V4.0** 生产级工程化 | 保证可靠性、可观测性、自愈能力 | Pydantic AI + LLM as Judge + RAGAs 评估 + Agent 自愈 + Linter + 提示词 XML 隔离 + GraphRAG + Logfire 可观测性 |

没错，你听过的 **LangChain、LangGraph、LlamaIndex、CrewAI、Pydantic AI、MCP、GraphRAG、RAGAs……** 全部会落地到真实项目里，而不是纸上谈兵。

---

## ✅ 当前版本（V1.5）已实现什么？

基于上述规划，当前代码已完成 **V1.5 增强版基础 RAG + 简单 Agent**，具体包括：

| 模块 | 功能 | 解决问题 |
|------|------|----------|
| **多格式解析** | 支持 PDF（转 Markdown）、Word、Excel | 统一处理企业常见文档格式 |
| **智能分块** | 层级分块（按标题）+ 语义分块（递归切分）组合策略 | 兼顾文档结构与语义连贯性 |
| **Q2Q 预生成问题** | 为每个块生成 3 个可能被问到的问题 | 提升检索召回率，让用户问题更易命中 |
| **元数据增强** | 提取标签、摘要、命名实体 | 丰富检索过滤条件和上下文信息 |
| **本地向量库** | Chroma + Ollama (qwen3-embedding) 持久化存储 | 数据不出内网，降低调用成本 |
| **LangGraph Agent** | ReAct 模式，自主调用知识库检索工具 | 实现多轮对话与工具决策 |
| **来源引用** | 返回页码、章节、父级上下文 | 回答可溯源，减少幻觉 |
| **一键索引流水线** | 解析 → 清洗 → 分块 → 增强 → 入库 全自动 | 开箱即用，无需手动操作 |

> 🚧 **下一站 V2.0**：将引入 MCP 协议、Text-to-SQL、更复杂的 LangGraph 工作流编排。

---

## 🛠 技术栈（V1.5）

| 类别 | 技术/库 |
|------|---------|
| **LLM 框架** | LangChain 1.3.13, LangGraph |
| **向量数据库** | Chroma 1.5.9 |
| **嵌入模型** | Ollama + qwen3-embedding（远程服务） |
| **大语言模型** | DeepSeek v4（OpenAI 兼容 API） |
| **文档解析** | pymupdf4llm (PDF), python-docx (Word), openpyxl (Excel) |
| **分块** | langchain-text-splitters（递归分割 + Markdown 标题分割） |
| **数据校验** | Pydantic 2.13 |
| **HTTP 客户端** | httpx（带请求日志扩展） |

---

## 🚀 快速开始（5 分钟跑通）

### 1. 环境要求
- Python 3.14+
- [Ollama](https://ollama.com/) 服务（需已拉取 `qwen3-embedding` 模型）
- DeepSeek API Key（或其他兼容 OpenAI 的 LLM）

### 2. 克隆 & 安装依赖
git clone https://github.com/your-username/docmind.git
cd docmind
推荐使用 uv（自动使用清华镜像加速）：


pip install uv                # 安装 uv
uv pip install -e .           # 安装依赖
或使用 pip（手动指定镜像）：


pip install -e . -i https://pypi.tuna.tsinghua.edu.cn/simple
### 3. 配置环境变量
创建 .env 文件，内容如下：

.env
DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-v4-flash

OLLAMA_BASE_URL=http://yourOllamaIp:11434   # 改成你的 Ollama 地址
EMBEDDING_MODEL=qwen3-embedding:4b

CHUNK_SIZE=500
CHUNK_OVERLAP=50
### 4. 生成测试文档（可选）

python generate_test_files.py   # 会在 ./docs/ 下生成 PDF/Word/Excel 示例
### 5. 启动 DocMind

python main.py
启动后会自动索引 ./docs 目录下的文档，然后进入交互式问答。输入 exit 退出。

📁 项目结构
text
docmind/
├── core/                     # 配置、模型、HTTP 客户端
├── cleaners/                 # 文本噪声清洗
├── parsers/                  # PDF / Word / Excel 解析器
├── chunkers/                 # 层级分块 + 语义分块 + 工厂组合
├── enhancers/                # Q2Q 预生成问题 + 元数据生成
├── stores/                   # Chroma 向量库 + 索引流水线
├── tools/                    # LangChain Agent 工具（知识库检索）
├── embeddings.py             # Ollama 嵌入连接
├── main.py                   # 主入口
├── generate_test_files.py    # 测试文档生成
└── pyproject.toml            # 依赖管理
💬 运行效果示例
索引过程：

text
DocMind V1.5 启动中...
📄 步骤1: 解析文档...
✂️ 步骤2: 智能分块...
🤔 步骤3: Q2Q 预生成问题...
🏷️ 步骤4: LLM 生成元数据...
💾 步骤5: 存入向量库...
✅ 成功索引 42 个切片
问答交互：

text
你: 2026 Q2 销售报表中，哪个产品线增长率最高？
------------------------------------------------------------
🤖 DocMind V1.5: 根据“销售报表.pdf”第2页的数据，智能助手产品线增长率为25%，文档解析为12.5%，数据中台为33%，因此数据中台增长率最高。
------------------------------------------------------------
🧭 通过这个项目，你会获得什么？
✅ 一张清晰的技术地图，知道什么时候用什么技术，为什么用

✅ 一套可复用的项目脚手架，后续任何智能体项目都可以在此基础上扩展

✅ 对 Java 工程师友好的讲解风格（特别关注类型、接口、设计模式）

✅ 每个版本都有可演示的 Demo，学完就能写在简历上

✅ 踩坑记录 + 最佳实践（如如何避免 RAG 幻觉、如何调优检索效果）

课程地址：https://blog.csdn.net/qq_27031301/category_13188659.html
