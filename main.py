# @file : main.py
# 从 langchain_core.messages 导入 AIMessage 类，用于处理 AI 回复消息
from langchain_core.messages import AIMessage
# 从 langchain_openai 导入 ChatOpenAI 类，用于初始化大语言模型客户端
from langchain_openai import ChatOpenAI
# 从 langchain.agents 导入 create_agent 函数，用于创建智能体
from langchain.agents import create_agent
# 从 langgraph.checkpoint.memory 导入 MemorySaver，用于对话状态记忆
from langgraph.checkpoint.memory import MemorySaver

# 从核心配置模块导入 Config，获取应用配置
from core.config import Config
# 从核心 HTTP 客户端模块导入 LoggingHttpClient，用于带日志的 HTTP 请求
from core.http_client import LoggingHttpClient
# 从工具模块导入知识库查询工具函数
from tools.rag_tool import query_knowledge_base
from tools.sql_tool import query_sql_database          # 🆕 新增导入
# 从向量存储索引管道模块导入索引函数
from stores.index_pipeline import index_pipeline

# ---------- 初始化 ----------
# 验证配置项是否完整有效（如 API 密钥等）
Config.validate()
# 创建带有日志功能的 HTTP 客户端，设置超时时间为 60 秒
http_client = LoggingHttpClient(timeout=60.0)

# 初始化 ChatOpenAI 大语言模型实例
llm = ChatOpenAI(
    # 模型名称（从配置中读取）
    model=Config.LLM_MODEL,
    # API 密钥（从配置中读取 DeepSeek API 密钥）
    api_key=Config.DEEPSEEK_API_KEY,
    # API 基础 URL（从配置中读取 DeepSeek 端点）
    base_url=Config.DEEPSEEK_BASE_URL,
    # 温度参数设为 0.7，控制回复的随机性
    temperature=0.7,
    # 传入自定义 HTTP 客户端
    http_client=http_client
)

# ---------- 启动时索引 ----------
# 打印分隔线和启动信息
print("=" * 60)
print("DocMind 启动中...")
print("=" * 60)
# 调用索引管道，指定文档目录和 LLM 实例
index_pipeline(docs_dir="./docs", llm=llm)

# ---------- 创建 Agent ----------
# 创建内存检查点保存器，用于存储对话历史
memory = MemorySaver()
# 使用 create_agent 创建智能体
agent = create_agent(
    # 指定使用的模型
    model=llm,
    # 提供工具列表（知识库查询工具）
    tools=[query_knowledge_base, query_sql_database],  # 🆕 加入第二个工具
    # 设置系统提示词，指导智能体行为
    system_prompt=(
        "你是企业文档智能助手 DocMind 。\n"
        "1. 当用户询问 PDF/Word/Excel 里的内容时，使用 query_knowledge_base。\n"
        "2. 当用户询问数据报表、财务数字、统计指标时，请根据问题生成 SQL，使用 query_sql_database 查询。\n"
        "3. 如果问题需要同时用到两者，你可以先查数据库，再查文档，最后汇总。\n"
        "4. 回答要注明数据来源（数据库或文档）。"
    ),
    # 传入检查点保存器，实现对话记忆
    checkpointer=memory
)

# ---------- 对话循环 ----------
# 打印就绪信息和提示
print("\n" + "=" * 60)
print("DocMind 已就绪")
print("输入 'exit' 退出")
print("=" * 60)

# 设置线程 ID，用于区分不同用户的对话
thread_id = "user_001"
# 进入无限循环，持续接收用户输入
while True:
    # 获取用户输入（去除首尾空白）
    user_input = input("\n你: ")
    # 如果用户输入 'exit'（不区分大小写），则退出循环
    if user_input.lower() == "exit":
        break
    # 如果输入为空或仅有空白，则跳过本次循环
    if not user_input.strip():
        continue

    # 调用智能体的 invoke 方法，传入用户消息和配置（包含线程 ID）
    result = agent.invoke(
        {"messages": [{"role": "user", "content": user_input}]},
        config={"configurable": {"thread_id": thread_id}}
    )

    # 初始化变量，用于存储最后一条 AI 消息
    last_ai_msg = None
    # 反向遍历智能体返回的消息列表（从后向前）
    for msg in reversed(result['messages']):
        # 如果消息是 AIMessage 类型且包含内容
        if isinstance(msg, AIMessage) and msg.content:
            # 赋值并跳出循环
            last_ai_msg = msg
            break

    # 打印分隔线
    print("-" * 60)
    # 如果找到了 AI 消息，则打印其内容
    if last_ai_msg:
        print(f"🤖 DocMind: {last_ai_msg.content}")
    else:
        # 否则打印未获取到有效回复的提示
        print("🤖 DocMind: (未获取到有效回复)")
    # 打印分隔线
    print("-" * 60)