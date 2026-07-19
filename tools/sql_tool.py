# @file ： tools/sql_tool.py

# 导入 psycopg2，用于连接和操作 PostgreSQL 数据库
import psycopg2
# 从 psycopg2 中导入 OperationalError，用于捕获数据库操作异常
from psycopg2 import OperationalError
# 从 pydantic 导入 BaseModel 和 Field，用于定义工具输入参数的结构和描述
from pydantic import BaseModel, Field
# 从 langchain.tools 导入 tool 装饰器，用于将函数注册为 LangChain 工具
from langchain.tools import tool

# 从 core.config 导入 Config，获取数据库连接配置（主机、端口、库名、用户名、密码等）
from core.config import Config


# 定义工具输入参数的 Pydantic 模型，用于校验和描述
class SQLInput(BaseModel):
    # query 字段为字符串类型，必须提供，描述为只读 SQL 查询，强制要求以 SELECT 开头
    query: str = Field(
        description="合法的只读 SQL 查询语句，必须以 SELECT 开头，不要包含 INSERT/UPDATE/DELETE。"
    )


# 使用 @tool 装饰器将此函数声明为 LangChain 工具，指定参数模型和工具描述
@tool(args_schema=SQLInput, description="查询 PostgreSQL 数据库中的结构化数据（如财务表、销售记录）。仅支持 SELECT。")
def query_sql_database(query: str) -> str:
    """
    连接远程 PostgreSQL（192.168.0.31）执行查询，返回 Markdown 表格。
    """
    # 去除查询字符串首尾的空白字符
    clean_query = query.strip()
    # 检查是否以 SELECT 开头（不区分大小写），否则拒绝执行并返回错误信息
    if not clean_query.upper().startswith("SELECT"):
        return "❌ 错误：出于安全考虑，仅支持 SELECT 只读查询。"

    # 构造数据库连接参数字典，从 Config 中读取配置
    conn_params = {
        "host": Config.PG_HOST,               # 数据库主机地址
        "port": Config.PG_PORT,               # 数据库端口
        "dbname": Config.PG_DB,               # 数据库名称
        "user": Config.PG_USER,               # 数据库用户名
        "password": Config.PG_PASSWORD,       # 数据库密码
        "connect_timeout": 5,                 # 连接超时秒数
        "client_encoding": "utf8",            # 客户端字符编码，防止中文乱码
    }

    try:
        # 使用参数建立数据库连接
        conn = psycopg2.connect(**conn_params)
        """ ** 是 Python 中的字典解包（Dictionary Unpacking）语法，也叫关键字参数解包。
        简单来说：** 会把一个字典拆解成 key=value 形式的关键字参数，传递给函数。"""
        # 设置会话为只读模式，并禁用自动提交（确保只读）
        conn.set_session(readonly=True, autocommit=False)
        # 创建游标对象用于执行 SQL
        cur = conn.cursor()
        # 执行清理后的 SQL 查询
        cur.execute(clean_query)

        # 如果游标没有描述信息（即无结果集），则关闭游标和连接，返回执行成功无数据
        if cur.description is None:
            cur.close()
            conn.close()
            return "✅ 查询执行成功，无返回数据。"

        # 从游标描述中提取列名作为表头
        headers = [desc[0] for desc in cur.description]
        # 获取所有查询结果行
        rows = cur.fetchall()

        # 定义最大返回行数，防止结果过大
        MAX_ROWS = 30
        truncated = False
        # 如果结果行数超过最大行数，则截断并标记为已截断
        if len(rows) > MAX_ROWS:
            rows = rows[:MAX_ROWS]
            truncated = True

        # 如果截断后没有行，返回执行成功但结果为空
        if not rows:
            return "✅ 查询执行成功，但结果为空（0 行）。"

        # 构造 Markdown 表格输出
        md_lines = []
        # 添加表头行，用管道符分隔各列
        md_lines.append("| " + " | ".join(headers) + " |")
        # 添加分隔行，每列使用三个短横线
        md_lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
        # 遍历每一行数据，将每个单元格转换为字符串，若为 None 则置为空字符串
        for row in rows:
            formatted = [str(cell) if cell is not None else "" for cell in row]
            md_lines.append("| " + " | ".join(formatted) + " |")

        # 将列表合并为多行字符串
        result_md = "\n".join(md_lines)
        # 如果结果被截断，添加警告信息
        if truncated:
            result_md += f"\n\n⚠️ 结果超过 {MAX_ROWS} 行，仅展示前 {MAX_ROWS} 行。"

        # 关闭游标和连接，释放资源
        cur.close()
        conn.close()
        # 返回 Markdown 表格结果
        return result_md

    # 捕获数据库连接或操作错误（OperationalError）
    except OperationalError as e:
        # 返回友好的错误提示，包含主机、端口以及排查建议
        return (
            f"❌ 数据库连接失败（{Config.PG_HOST}:{Config.PG_PORT}）。\n"
            f"请检查：\n"
            f"1. Docker 容器是否运行\n"
            f"2. 端口映射是否正确 (-p 5432:5432)\n"
            f"3. 用户名/密码是否正确\n"
            f"错误详情: {e}"
        )
    # 捕获其他所有异常，返回通用错误信息
    except Exception as e:
        return f"❌ SQL 执行异常: {e}"