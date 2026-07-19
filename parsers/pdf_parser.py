# @file : pdf_parser
# 导入操作系统接口模块，用于文件和路径操作
import os
# 导入正则表达式模块，用于文本匹配与替换
import re
# 从 typing 模块导入 List 类型，用于类型提示
from typing import List
# 导入 PyMuPDF4LLM 库，用于将 PDF 转换为 Markdown 文本
import pymupdf4llm
# 从核心模型模块导入 DocumentChunk 数据类
from core.models import DocumentChunk
# 从文本清洗模块导入 clean_noise 清理函数
from cleaners.text_cleaner import clean_noise


# 定义解析 PDF 文件的函数，接收文件路径，返回 DocumentChunk 列表
def parse_pdf(file_path: str) -> List[DocumentChunk]:
    # 初始化一个空列表，用于存储所有的文档块
    chunks = []
    # 调用 pymupdf4llm 将 PDF 内容转换为 Markdown 格式的字符串 (只能还是文本转换，不能ocr识别)
    md_text = pymupdf4llm.to_markdown(file_path)
    # 按两个换行符分割 Markdown 文本，得到内容块列表（段落、表格、标题等）
    blocks = md_text.split("\n\n")
    # 初始化页码计数器，后续用于估算每个块所在的页码
    page_num = 1
    # 初始化当前章节标题变量，用于记录最近遇到的标题
    current_section = ""

    # 遍历所有内容块，i 为索引，block 为块内容
    for i, block in enumerate(blocks):
        # 如果块为空或只包含空白字符，则跳过该块
        if not block or not block.strip():
            continue
        # 调用 clean_noise 清洗当前块，去除噪声（多余空格、特殊符号等）
        clean_block = clean_noise(block)
        # 如果清洗后的内容为空，则跳过该块
        if not clean_block:
            continue

        # 默认设置块类型为普通段落
        chunk_type = "paragraph"
        # 如果清洗内容以竖线开头且包含 "---"，则判定为表格
        if clean_block.startswith("|") and "---" in clean_block:
            # 将块类型设为表格
            chunk_type = "table"
        # 否则如果清洗内容以井号开头，则判定为标题
        elif clean_block.startswith("#"):
            # 将块类型设为标题
            chunk_type = "heading"
            # 使用正则去除开头的井号和空格，提取纯标题文本，并更新当前章节
            current_section = re.sub(r'^#+\s*', '', clean_block).strip()

        # 创建 DocumentChunk 对象，封装当前块的所有信息
        chunk = DocumentChunk(
            # 清洗后的文本内容
            content=clean_block,
            # 源文件名（从路径中提取）
            source_file=os.path.basename(file_path),
            # 估算页码（每 5 个块大致递增 1 页）
            page_num=page_num + (i // 5),
            # 如果是标题块则不记录章节路径，否则记录当前章节
            section_path=current_section if chunk_type != "heading" else None,
            # 块类型（paragraph / table / heading）
            chunk_type=chunk_type,
            # 原始块的字符长度（清洗前）
            original_length=len(block),
            # 清洗后块的字符长度
            clean_length=len(clean_block)
        )
        # 将构造好的块对象添加到结果列表中
        chunks.append(chunk)

    # 返回包含所有文档块的列表
    return chunks