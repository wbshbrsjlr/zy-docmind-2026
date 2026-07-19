# @file : stores/index_pipeline.py
# 导入操作系统接口模块，用于文件和目录操作
import os
# 从 typing 模块导入 List 类型，用于类型提示
from typing import List
# 从 langchain_openai 导入 ChatOpenAI 类，用于调用大语言模型
from langchain_openai import ChatOpenAI
# 从核心配置模块导入 Config，获取分块大小等配置
from core.config import Config
# 从核心模型模块导入 DocumentChunk 数据类
from core.models import DocumentChunk
# 从解析器基础模块导入 load_documents 函数，用于根据文件类型解析文档
from parsers.base import load_documents
# 从分块器工厂模块导入 split_chunk 函数，进行智能分块
from chunkers.chunker_factory import split_chunk
# 从增强器模块导入 Q2Q 问题生成函数
from enhancers.q2q_augmenter import augment_chunks_with_questions
# 从增强器模块导入元数据生成函数
from enhancers.metadata_generator import augment_chunks_with_metadata
# 从向量存储模块导入获取向量存储实例和转换函数
from stores.vector_store import get_vector_store, _chunk_to_langchain_doc


# 定义索引管道函数，接收文档目录和可选的 LLM 实例，返回成功索引的文档数量
def index_pipeline(docs_dir: str = "./docs", llm: ChatOpenAI = None) -> int:
    # 检查文档目录是否存在
    if not os.path.exists(docs_dir):
        # 如果不存在，则创建目录（包括必要的父目录）
        os.makedirs(docs_dir, exist_ok=True)
        # 打印提示信息，要求用户放入文档后重启
        print("📁 已创建 docs 文件夹，请放入文档后重启")
        # 返回 0 表示未索引任何文档
        return 0

    # 获取文档目录下所有支持的文件（.pdf, .docx, .xlsx）
    files = [f for f in os.listdir(docs_dir) if f.endswith((".pdf", ".docx", ".xlsx"))]
    # 如果没有找到任何支持的文件
    if not files:
        # 打印提示信息
        print("📂 docs 文件夹为空")
        # 返回 0
        return 0

    # 打印开始解析文档的步骤信息
    print("📄 步骤1: 解析文档...")
    # 初始化空列表，用于存储所有解析出的原始块
    all_chunks = []
    # 遍历每个文件名
    for filename in files:
        # 拼接完整的文件路径
        file_path = os.path.join(docs_dir, filename)
        # 打印正在处理的文件名
        print(f"  - {filename}")
        # 调用 load_documents 解析该文件，返回文档块列表
        chunks = load_documents(file_path)
        # 将解析出的块扩展到总列表中
        all_chunks.extend(chunks)

    # 如果没有解析到任何有效内容
    if not all_chunks:
        # 打印警告信息
        print("⚠️ 未解析到有效内容")
        # 返回 0
        return 0
    # 打印解析出的原始切片数量
    print(f"  共解析 {len(all_chunks)} 个原始切片")

    # 打印智能分块步骤信息
    print("✂️ 步骤2: 智能分块（层级 + 语义）...")
    # 初始化最终块列表
    final_chunks = []
    # 遍历每个原始块
    for chunk in all_chunks:
        # 如果当前块内容长度超过配置的最大块大小
        if len(chunk.content) > Config.CHUNK_SIZE:
            # 调用 split_chunk 进行分块（先层级后语义）
            sub_chunks = split_chunk(chunk)
            # 将分块后的子块扩展到最终列表
            final_chunks.extend(sub_chunks)
        else:
            # 否则直接保留该块
            final_chunks.append(chunk)
    # 打印最终生成的切片数量
    print(f"  共生成 {len(final_chunks)} 个最终切片")

    # 如果传入了 LLM 实例
    if llm:
        # 打印 Q2Q 生成问题步骤信息
        print("🤔 步骤3: Q2Q 预生成问题...")
        # 调用问题生成增强函数，更新 final_chunks
        final_chunks = augment_chunks_with_questions(final_chunks, llm)

    # 如果传入了 LLM 实例
    if llm:
        # 打印元数据生成步骤信息
        print("🏷️ 步骤4: LLM 生成元数据...")
        # 调用元数据生成增强函数，更新 final_chunks
        final_chunks = augment_chunks_with_metadata(final_chunks, llm)

    # 打印存入向量库步骤信息
    print("💾 步骤5: 存入向量库...")
    # 获取向量存储实例（单例）
    store = get_vector_store()
    # 将所有最终块转换为 LangChain Document 对象列表
    docs_to_add = [_chunk_to_langchain_doc(chunk) for chunk in final_chunks]
    # 如果有文档需要添加
    if docs_to_add:
        # 调用向量存储的 add_documents 方法批量添加
        store.add_documents(docs_to_add)
        # 打印成功索引的切片数量
        print(f"✅ 成功索引 {len(docs_to_add)} 个切片")

    # 打印空行和索引统计信息
    print("\n📊 索引统计:")
    # 打印总原始切片数
    print(f"  总原始切片数: {len(all_chunks)}")
    # 打印最终切片数
    print(f"  最终切片数: {len(final_chunks)}")
    # 打印压缩比（原始/最终）
    print(f"  压缩比: {len(all_chunks) / len(final_chunks):.2f}x")
    # 打印向量库集合名称
    print(f"  向量库集合: docmind_kb_v15")
    # 返回成功添加的文档数量
    return len(docs_to_add)