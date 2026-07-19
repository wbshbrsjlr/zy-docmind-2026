# @file : chunkers/chunker_factory.py
# 从 typing 模块导入 List 类型，用于函数返回值的类型提示
from typing import List
# 从核心模型模块导入 DocumentChunk 数据类，用于封装文档块
from core.models import DocumentChunk
# 从语义分块器模块导入 SemanticChunker 类，用于按语义切分长文本
from chunkers.semantic_chunker import SemanticChunker
# 从层级分块器模块导入 HierarchicalChunker 类，用于按 Markdown 标题层级切分
from chunkers.hierarchical_chunker import HierarchicalChunker

# 初始化全局变量 _semantic 为 None，用于缓存语义分块器单例
_semantic = None
# 初始化全局变量 _hierarchical 为 None，用于缓存层级分块器单例
_hierarchical = None

# 定义获取语义分块器实例的函数，实现单例模式
def get_semantic():
    # 声明使用全局变量 _semantic
    global _semantic
    # 如果 _semantic 尚未初始化，则创建一个新的 SemanticChunker 实例
    if _semantic is None:
        _semantic = SemanticChunker()
    # 返回语义分块器实例
    return _semantic

# 定义获取层级分块器实例的函数，实现单例模式
def get_hierarchical():
    # 声明使用全局变量 _hierarchical
    global _hierarchical
    # 如果 _hierarchical 尚未初始化，则创建一个新的 HierarchicalChunker 实例
    if _hierarchical is None:
        _hierarchical = HierarchicalChunker()
    # 返回层级分块器实例
    return _hierarchical

# 定义智能拆分函数，根据内容特征选择合适的拆分策略
def split_chunk(chunk: DocumentChunk) -> List[DocumentChunk]:
    # 判断内容是否以 Markdown 标题开头（支持 #, ##, ###）
    if any(chunk.content.startswith(header) for header in ["#", "##", "###"]):
        # 若包含标题，则获取层级分块器实例
        hierarchical = get_hierarchical()
        # 调用层级分块器进行拆分，得到初步子块列表
        result = hierarchical.split(chunk)
        # 对过长的子块再走语义分块，初始化最终结果列表
        final = []
        # 遍历每个初步子块
        for sub in result:
            # 如果子块内容长度超过 500 字符，则需进一步切分
            if len(sub.content) > 500:
                # 获取语义分块器实例
                semantic = get_semantic()
                # 对当前子块进行语义切分，并将结果扩展到 final 列表
                final.extend(semantic.split(sub))
            else:
                # 如果子块长度适中，直接保留
                final.append(sub)
        # 返回经过两级处理后的最终块列表
        return final
    else:
        # 若不包含标题，直接使用语义分块器进行切分
        semantic = get_semantic()
        # 返回语义分块的结果
        return semantic.split(chunk)