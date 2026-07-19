# @file : chunkers/semantic_chunker.py
# 从 typing 模块导入 List 类型，用于类型提示
from typing import List
# 从 langchain_text_splitters 导入递归字符文本分割器，用于按语义切分长文本
from langchain_text_splitters import RecursiveCharacterTextSplitter
# 从核心配置模块导入 Config，获取分块大小和重叠等配置参数
from core.config import Config
# 从核心模型模块导入 DocumentChunk 数据类，用于封装文档块
from core.models import DocumentChunk


# 定义语义分块器类，负责将过长的文档块拆分为更小的子块
class SemanticChunker:
    # 定义类的初始化方法，在创建实例时调用
    def __init__(self):
        # 创建一个 RecursiveCharacterTextSplitter 实例并赋值给实例变量 splitter
        self.splitter = RecursiveCharacterTextSplitter(
            # 从配置中获取每个块的最大字符数
            chunk_size=Config.CHUNK_SIZE,
            # 从配置中获取块之间重叠的字符数
            chunk_overlap=Config.CHUNK_OVERLAP,
            # 设置分割优先级：优先按双换行、单换行、句号、感叹号、问号、分号、逗号、空格、字符依次切分
            separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""]
        )

    # 定义拆分方法，接收一个 DocumentChunk 对象，返回拆分后的 DocumentChunk 列表
    def split(self, chunk: DocumentChunk) -> List[DocumentChunk]:
        # 如果当前块的内容长度不超过配置的最大块大小，则无需拆分，直接返回包含原块的列表
        if len(chunk.content) <= Config.CHUNK_SIZE:
            return [chunk]
        # 调用分割器的 split_text 方法，将内容按分隔符切分为多个子文本片段
        sub_texts = self.splitter.split_text(chunk.content)
        # 初始化空列表，用于存储生成的子块对象
        children = []
        # 遍历每个子文本片段
        for sub_text in sub_texts:
            # 为每个子片段创建一个新的 DocumentChunk 对象，并添加到 children 列表中
            children.append(DocumentChunk(
                # 子块的内容为切分后的子文本
                content=sub_text,
                # 继承原块的源文件名
                source_file=chunk.source_file,
                # 继承原块的页码
                page_num=chunk.page_num,
                # 继承原块的章节路径
                section_path=chunk.section_path,
                # 继承原块的块类型
                chunk_type=chunk.chunk_type,
                # 记录父块 ID：如果原块有 parent_id 则使用，否则使用原块的内存地址作为父 ID（用于追踪层级关系）
                parent_id=chunk.parent_id or str(id(chunk)),
                # 记录子块的原始长度（切分后的长度）
                original_length=len(sub_text),
                # 记录子块清洗后的长度（去除首尾空白后的长度）
                clean_length=len(sub_text.strip())
            ))
        # 返回拆分后的所有子块列表
        return children