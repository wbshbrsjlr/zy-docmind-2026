# @file : stores/vector_store.py
# 导入 hashlib 模块，用于生成哈希值作为文档 ID
import hashlib
# 从 typing 模块导入多种类型，用于类型提示（列表、可选、字典、任意类型、元组）
from typing import List, Optional, Dict, Any, Tuple
# 从 langchain_chroma 导入 Chroma 向量数据库类
from langchain_chroma import Chroma
# 从 langchain_core.documents 导入 Document 类，用于 LangChain 文档对象
from langchain_core.documents import Document
# 从核心配置模块导入 Config，获取配置参数
from core.config import Config
# 从核心模型模块导入 DocumentChunk 数据类，用于封装文档块
from core.models import DocumentChunk
# 从 embeddings 模块导入获取 Ollama 嵌入函数的函数
from embeddings import get_ollama_embeddings

# 初始化全局变量 _vector_store 为 None，用于缓存向量存储单例
_vector_store = None

# 定义获取向量存储实例的函数，接收集合名称参数，返回 Chroma 对象
def get_vector_store(collection_name: str = "docmind_kb_v15") -> Chroma:
    # 声明使用全局变量 _vector_store
    global _vector_store
    # 如果 _vector_store 尚未初始化，则创建新的 Chroma 实例
    if _vector_store is None:
        _vector_store = Chroma(
            # 设置向量数据库的集合名称
            collection_name=collection_name,
            # 设置嵌入函数，从 Ollama 获取
            embedding_function=get_ollama_embeddings(),
            # 设置持久化目录，用于存储向量数据
            persist_directory="./chroma_db_v15"
        )
    # 返回向量存储实例
    return _vector_store

# 定义内部函数，构建增强文本（包含问题、摘要、原文）
def _build_augmented_text(chunk: DocumentChunk) -> str:
    # 初始化列表，存储各部分文本
    parts = []
    # 如果文档块包含生成的问题列表，则组装问题部分
    if chunk.generated_questions:
        # 添加“用户可能这样问”前缀，并用分号连接所有问题
        parts.append("【用户可能这样问】" + "；".join(chunk.generated_questions))
    # 如果文档块包含摘要，则添加摘要部分
    if chunk.summary:
        parts.append("【摘要】" + chunk.summary)
    # 添加原文部分
    parts.append("【原文】" + chunk.content)
    # 将所有部分用两个换行符连接，返回增强后的文本
    return "\n\n".join(parts)

# 定义内部函数，将 DocumentChunk 转换为元数据字典
def _chunk_to_metadata(chunk: DocumentChunk) -> Dict[str, Any]:
    # 返回包含各种元数据字段的字典
    return {
        # 源文件名
        "source_file": chunk.source_file,
        # 页码，若为 None 则设为 0
        "page_num": chunk.page_num or 0,
        # 章节路径，若为 None 则设为空字符串
        "section_path": chunk.section_path or "",
        # 块类型
        "chunk_type": chunk.chunk_type,
        # 原始长度
        "original_length": chunk.original_length,
        # 清洗后长度
        "clean_length": chunk.clean_length,
        # 标签列表转为逗号分隔的字符串
        "tags": ",".join(chunk.tags) if chunk.tags else "",
        # 摘要，若为 None 则设为空字符串
        "summary": chunk.summary or "",
        # 实体列表转为逗号分隔的字符串
        "entities": ",".join(chunk.entities) if chunk.entities else "",
        # 父块 ID，若为 None 则设为空字符串
        "parent_id": chunk.parent_id or "",
        # 生成问题的数量
        "question_count": len(chunk.generated_questions),
    }

# 定义内部函数，将 DocumentChunk 转换为 LangChain Document 对象
def _chunk_to_langchain_doc(chunk: DocumentChunk) -> Document:
    # 调用 _build_augmented_text 构建增强文本作为页面内容
    augmented_text = _build_augmented_text(chunk)
    # 调用 _chunk_to_metadata 获取元数据字典
    metadata = _chunk_to_metadata(chunk)
    # 计算内容哈希值，用于生成唯一文档 ID
    content_hash = hashlib.md5(chunk.content.encode("utf-8")).hexdigest()
    # 组合文档 ID：源文件名 + 页码 + 哈希前8位
    doc_id = f"{chunk.source_file}_{chunk.page_num}_{content_hash[:8]}"
    # 创建并返回 LangChain Document 对象
    return Document(page_content=augmented_text, metadata=metadata, id=doc_id)

# 定义知识库搜索函数，接收查询和返回数量，返回文档块和相似度分数的列表
def search_knowledge_base(query: str, k: int = 3) -> List[Tuple[DocumentChunk, float]]:
    # 获取向量存储实例
    store = get_vector_store()
    # 执行相似度搜索，返回文档和分数的列表
    docs_with_scores = store.similarity_search_with_score(query, k=k)
    # 初始化结果列表
    results = []
    # 遍历搜索出的文档及其分数
    for doc, score in docs_with_scores:
        # 提取元数据
        meta = doc.metadata
        # 从元数据和页面内容构造 DocumentChunk 对象
        chunk = DocumentChunk(
            # 页面内容（即增强文本）作为 content
            content=doc.page_content,
            # 源文件名
            source_file=meta.get("source_file", ""),
            # 页码
            page_num=meta.get("page_num"),
            # 章节路径
            section_path=meta.get("section_path"),
            # 块类型
            chunk_type=meta.get("chunk_type", "paragraph"),
            # 标签列表（从逗号分隔字符串解析）
            tags=meta.get("tags", "").split(",") if meta.get("tags") else [],
            # 摘要
            summary=meta.get("summary", ""),
            # 实体列表（从逗号分隔字符串解析）
            entities=meta.get("entities", "").split(",") if meta.get("entities") else [],
            # 父块 ID
            parent_id=meta.get("parent_id"),
        )
        # 将块和分数添加到结果列表
        results.append((chunk, score))
    # 返回搜索结果
    return results

# 定义获取父级上下文的函数，根据子块的 parent_id 查找父块
def get_parent_context(chunk: DocumentChunk) -> Optional[DocumentChunk]:
    # 如果当前块没有 parent_id，则直接返回 None
    if not chunk.parent_id:
        return None
    # 尝试执行查询
    try:
        # 获取向量存储实例
        store = get_vector_store()
        # 使用相似度搜索并添加过滤条件，只返回 parent_id 匹配的文档（取第一个）
        docs = store.similarity_search(chunk.content, k=1, filter={"parent_id": chunk.parent_id})
        # 如果找到文档
        if docs:
            # 提取第一个文档的元数据
            meta = docs[0].metadata
            # 构造并返回父级 DocumentChunk 对象
            return DocumentChunk(
                # 页面内容
                content=docs[0].page_content,
                # 源文件名
                source_file=meta.get("source_file", ""),
                # 页码
                page_num=meta.get("page_num"),
                # 章节路径
                section_path=meta.get("section_path"),
                # 块类型
                chunk_type=meta.get("chunk_type", "paragraph"),
            )
    # 捕获异常并打印错误信息
    except Exception as e:
        print(f"⚠️ 获取父级上下文失败: {e}")
    # 未找到或发生异常则返回 None
    return None