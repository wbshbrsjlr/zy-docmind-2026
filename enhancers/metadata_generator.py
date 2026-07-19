# @file : enhancers/metadata_generator.py
# 从 typing 模块导入 List 和 Tuple 类型，用于类型提示
from typing import List, Tuple
# 从 langchain_openai 导入 ChatOpenAI 类，用于调用大语言模型
from langchain_openai import ChatOpenAI
# 从核心模型模块导入 DocumentChunk 数据类，用于封装文档块
from core.models import DocumentChunk


# 定义为单个文档块生成元数据（标签、摘要、实体）的函数，返回三元组
def generate_metadata_for_chunk(chunk: DocumentChunk, llm: ChatOpenAI) -> Tuple[List[str], str, List[str]]:
    # 截取文档块内容的前 600 个字符作为预览，避免超出模型上下文限制
    content_preview = chunk.content[:600]
    # 构建发送给 LLM 的提示词，要求提取标签、摘要和实体三类信息
    prompt = f"""
请分析以下文档片段，提取三类信息（每行一个标签）：
标签：关键词1, 关键词2, 关键词3
摘要：一句话摘要（20字内）
实体：实体1, 实体2, 实体3

片段：{content_preview}
"""
    # 尝试执行 LLM 调用，捕获可能发生的异常
    try:
        # 调用 LLM 的 invoke 方法，传入提示词获取响应对象
        response = llm.invoke(prompt)
        # 提取响应内容，去除首尾空白，并按换行符拆分成行列表
        lines = response.content.strip().split("\n")
        # 初始化标签列表、摘要字符串、实体列表
        tags, summary, entities = [], "", []
        # 遍历每一行响应文本
        for line in lines:
            # 去除当前行的首尾空白
            line = line.strip()
            # 判断行是否以“标签”或“标签:”开头
            if line.startswith("标签") or line.startswith("标签:"):
                # 提取冒号后的部分，兼容中文冒号和英文冒号
                parts = line.split("：")[-1] if "：" in line else line.split(":")[-1]
                # 按逗号分割并去除每个标签的空格，生成标签列表
                tags = [t.strip() for t in parts.split(",") if t.strip()]
            # 否则判断行是否以“摘要”或“摘要:”开头
            elif line.startswith("摘要") or line.startswith("摘要:"):
                # 提取冒号后的部分，并去除首尾空白
                summary = line.split("：")[-1] if "：" in line else line.split(":")[-1]
                summary = summary.strip()
            # 否则判断行是否以“实体”或“实体:”开头
            elif line.startswith("实体") or line.startswith("实体:"):
                # 提取冒号后的部分
                parts = line.split("：")[-1] if "：" in line else line.split(":")[-1]
                # 按逗号分割并去除每个实体的空格，生成实体列表
                entities = [e.strip() for e in parts.split(",") if e.strip()]
        # 返回提取到的标签、摘要和实体
        return tags, summary, entities
    # 捕获所有异常，打印错误信息并返回默认空值
    except Exception as e:
        print(f"⚠️ 生成元数据失败: {e}")
        return [], "", []


# 定义批量增强文档块的函数，为每个块生成元数据并存入对象属性
def augment_chunks_with_metadata(chunks: List[DocumentChunk], llm: ChatOpenAI) -> List[DocumentChunk]:
    # 获取文档块总数，用于进度显示
    total = len(chunks)
    # 遍历所有文档块，i 为索引，chunk 为当前块对象
    for i, chunk in enumerate(chunks):
        # 打印进度信息，显示当前处理的文件及页码
        print(f"  元数据 {i+1}/{total}: {chunk.source_file} (第{chunk.page_num}页)")
        # 如果文档块内容长度小于 30 个字符，则跳过（内容太少无法提取有效元数据）
        if len(chunk.content) < 30:
            continue
        # 调用生成元数据函数，获取标签、摘要和实体
        tags, summary, entities = generate_metadata_for_chunk(chunk, llm)
        # 将标签列表赋值给当前块的 tags 属性
        chunk.tags = tags
        # 将摘要字符串赋值给当前块的 summary 属性
        chunk.summary = summary
        # 将实体列表赋值给当前块的 entities 属性
        chunk.entities = entities
    # 返回增强后的文档块列表（原列表被修改，此处返回便于链式调用）
    return chunks