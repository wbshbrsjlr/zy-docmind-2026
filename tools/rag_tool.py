# @file : tools/rag_tool.py
# 从 langchain.tools 导入 tool 装饰器，用于定义工具函数
from langchain.tools import tool
# 从 pydantic 导入 BaseModel 和 Field，用于定义输入参数模型
from pydantic import BaseModel, Field
# 从向量存储模块导入搜索知识库和获取父级上下文的函数
from stores.vector_store import search_knowledge_base, get_parent_context


# 定义搜索输入参数模型，继承自 BaseModel
class SearchInput(BaseModel):
    # 定义 query 字段，描述为"用户问题中的核心检索关键词，提取最相关的名词或短语"
    query: str = Field(description="用户问题中的核心检索关键词，提取最相关的名词或短语")


# 使用 @tool 装饰器将函数定义为工具，并指定参数模式为 SearchInput
# 🆕 显式提供 description，完全绕过 docstring 解析
@tool(args_schema=SearchInput, description="从企业文档知识库中检索相关信息。")
# 定义查询知识库的工具函数，接收 query 字符串，返回上下文文本
def query_knowledge_base(query: str) -> str:
    # 调用搜索函数，获取最多 3 个相关块及其相似度分数
    results = search_knowledge_base(query, k=3)
    # 如果没有搜索结果，返回提示信息
    if not results:
        return "知识库中未找到相关信息。请先上传文档。"
    # 初始化上下文部分列表
    context_parts = []
    # 遍历每个搜索结果（块和分数）
    for chunk, score in results:
        # 构建基本来源信息：文件名和页码
        part = f"【来源】{chunk.source_file} 第{chunk.page_num}页\n"
        # 如果块有章节路径，添加章节信息
        if chunk.section_path:
            part += f"【章节】{chunk.section_path}\n"
        # 如果块有标签，添加前5个标签
        if chunk.tags:
            part += f"【标签】{', '.join(chunk.tags[:5])}\n"
        # 添加块的内容
        part += f"【内容】{chunk.content}"
        # 尝试获取父级上下文
        parent = get_parent_context(chunk)
        # 如果存在父级块，添加父级内容（截取前300字符）
        if parent:
            part += f"\n【父级上下文】{parent.content[:300]}..."
        # 将组装好的部分添加到列表中
        context_parts.append(part)
    # 用分隔符连接所有部分，返回完整的上下文
    return "\n\n---\n\n".join(context_parts)