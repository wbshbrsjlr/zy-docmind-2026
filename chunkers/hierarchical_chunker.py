# @fiel : chunkers/hierarchical_chunker.py
# 从 typing 模块导入 List 类型，用于函数返回值的类型提示
from typing import List
# 从 langchain_text_splitters 导入 Markdown 标题分割器，用于按标题层级切分 Markdown 文档
from langchain_text_splitters import MarkdownHeaderTextSplitter
# 从核心模型模块导入 DocumentChunk 数据类，用于封装文档块
from core.models import DocumentChunk


# 定义层级分块器类，负责按 Markdown 标题层级将文档块拆分为带有层级结构的子块
class HierarchicalChunker:
    # 定义类的初始化方法，在创建实例时调用
    def __init__(self):
        # 设置要分割的 Markdown 标题层级，元组列表包含（标题标记，对应层级名称）
        self.headers_to_split_on = [("#", "h1"), ("##", "h2"), ("###", "h3"), ("####", "h4")]
        # 创建 MarkdownHeaderTextSplitter 实例并赋值给实例变量 splitter
        self.splitter = MarkdownHeaderTextSplitter(
            # 传入要分割的标题层级配置
            headers_to_split_on=self.headers_to_split_on,
            # 设置保留标题文本在内容中（不剥离），便于后续使用
            strip_headers=False
        )

    # 定义拆分方法，接收一个 DocumentChunk 对象，返回拆分后的 DocumentChunk 列表
    def split(self, chunk: DocumentChunk) -> List[DocumentChunk]:
        # 调用分割器的 split_text 方法，按标题将内容切分为多个带元数据的文档片段
        md_splits = self.splitter.split_text(chunk.content)
        # 初始化空列表，用于存储生成的子块对象
        children = []
        # 遍历每个分割后的文档片段
        for md_doc in md_splits:
            # 获取当前片段的元数据（包含标题层级信息）
            metadata = md_doc.metadata
            # 从元数据中提取所有非空的标题值，用 " > " 连接组成层级路径
            section_path = " > ".join([v for k, v in metadata.items() if v])
            # 为每个片段创建一个新的 DocumentChunk 对象，并添加到 children 列表中
            children.append(DocumentChunk(
                # 子块的内容为片段的主体文本
                content=md_doc.page_content,
                # 继承原块的源文件名
                source_file=chunk.source_file,
                # 继承原块的页码
                page_num=chunk.page_num,
                # 如果有元数据则使用生成的层级路径，否则继承原块的章节路径
                section_path=section_path or chunk.section_path,
                # 如果元数据存在（即该片段包含标题）则类型为 heading，否则继承原块类型
                chunk_type="heading" if metadata else chunk.chunk_type,
                # 记录父块 ID：如果原块有 parent_id 则使用，否则使用原块的内存地址
                parent_id=chunk.parent_id or str(id(chunk)),
                # 记录子块的原始长度（注意这里用了原块内容长度，可能需修正，但按原代码保留）
                original_length=len(chunk.content),
                # 记录子块清洗后的长度（即当前片段的长度）
                clean_length=len(md_doc.page_content)
            ))
        # 返回拆分后的所有子块列表
        return children