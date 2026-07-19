DocMind 是一个从零构建的生产级企业文档智能分析助手，基于 RAG + Agent 技术，支持多格式文档解析、智能检索、多轮对话，并提供完整的工程化实现。

🧭 本项目源自一篇系统课程：《从十年 Java 到智能体开发：我的全套 Python 智能体实战课程》，专为传统后端开发者转型 AI 应用而设计。

✨ 功能特性
📄 多格式文档解析
支持 PDF、Word (.docx)、Excel (.xlsx)，自动提取文本、表格和标题结构。

🧠 智能分块策略
结合层级分块（按 Markdown 标题）与语义分块（递归字符切分），兼顾结构完整性与语义连贯性。

🔍 增强检索（Q2Q + 元数据）

为每个块预生成可能被问到的问题（Q2Q），提升召回率。

自动提取标签、摘要、命名实体，丰富过滤条件与上下文信息。

🚀 本地向量库
基于 Chroma + Ollama 嵌入模型（qwen3-embedding），数据持久化存储，支持内网部署。

🤖 Agent 自主问答
使用 LangGraph 构建 ReAct Agent，自动调用知识库检索工具，并提供来源引用（页码、章节）。

💬 多轮对话记忆
通过 MemorySaver 保存对话历史，支持连续上下文问答。

📊 一键索引流水线
自动完成解析 → 清洗 → 分块 → 增强 → 入库，并提供统计信息（压缩比等）。

🛠 技术栈
类别	技术/库
LLM 框架	LangChain 1.3.13, LangGraph
向量数据库	Chroma 1.5.9
嵌入模型	Ollama + qwen3-embedding (远程服务)
大语言模型	DeepSeek v4 (通过 OpenAI 兼容 API)
文档解析	pymupdf4llm (PDF), python-docx (Word), openpyxl (Excel)
分块工具	langchain-text-splitters (递归分割 + Markdown 标题分割)
数据验证	Pydantic 2.13
HTTP 客户端	httpx (带日志扩展)
🚀 快速开始
1. 环境要求
Python 3.14 或更高

Ollama 服务（用于嵌入模型）

DeepSeek API Key（或其他兼容 OpenAI 的 LLM）

2. 安装依赖
bash
git clone https://github.com/your-username/docmind.git
cd docmind
pip install -e .   # 或使用 uv: uv pip install -e .
3. 配置环境变量
创建 .env 文件（参考 .env.example）：

env
DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-v4-flash

OLLAMA_BASE_URL=http://yourOllamaIp:11434   # 你的 Ollama 服务地址
EMBEDDING_MODEL=qwen3-embedding:4b

CHUNK_SIZE=500
CHUNK_OVERLAP=50
4. 准备文档
将你的 PDF / Word / Excel 文件放入 ./docs/ 目录（首次运行会自动创建）。

5. 运行
bash
python main.py
程序启动后会自动索引 ./docs 下的文档，然后进入交互式问答界面，输入问题即可获得回答，输入 exit 退出。

📁 项目结构
text
docmind/
├── core/                     # 核心基础设施
│   ├── config.py             # 配置管理
│   ├── models.py             # Pydantic 数据模型
│   └── http_client.py        # 带日志的 HTTP 客户端
├── cleaners/                 # 文本清洗
│   └── text_cleaner.py       # 去除页码、多余换行等噪声
├── parsers/                  # 文档解析器
│   ├── base.py               # 统一入口
│   ├── pdf_parser.py         # PDF → Markdown
│   ├── docx_parser.py        # Word 解析
│   └── excel_parser.py       # Excel 解析
├── chunkers/                 # 智能分块
│   ├── semantic_chunker.py   # 递归语义切分
│   ├── hierarchical_chunker.py # 按 Markdown 标题层级切分
│   └── chunker_factory.py    # 组合策略（先层级后语义）
├── enhancers/                # 文档增强
│   ├── q2q_augmenter.py      # 预生成问题
│   └── metadata_generator.py # 标签/摘要/实体提取
├── stores/                   # 向量存储
│   ├── vector_store.py       # Chroma 封装，增强文本构建，父级上下文
│   └── index_pipeline.py     # 一键索引流水线
├── tools/                    # Agent 工具
│   └── rag_tool.py           # 知识库检索工具（LangChain tool）
├── embeddings.py             # Ollama 嵌入连接
├── main.py                   # 主入口（Agent 对话循环）
├── generate_test_files.py    # 生成测试文档的辅助脚本
├── pyproject.toml            # 项目依赖
└── .env                      # 环境变量（需自行创建）
📖 使用示例
启动后索引信息：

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
🗺 版本演进规划
版本	核心目标	关键技术
V1.5（当前）	基础 RAG + 简单 Agent	多格式解析，Q2Q，元数据，LangGraph 工具调用
V2.0	Agent 自主规划与工具调用扩展	引入 MCP 协议，Text-to-SQL，复杂工作流编排
V3.0	高级 RAG + 多智能体协作	HyDE，MultiQuery，RRF，Rerank，CrewAI 多智能体
V4.0	生产级工程化	RAGAs 评估，LLM as Judge，自愈机制，可观测性
详细课程计划请参考 博客原文。
https://blog.csdn.net/qq_27031301/category_13188659.html