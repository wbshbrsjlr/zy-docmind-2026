# @file : parsers/docx_parser.py

# 导入操作系统接口模块，用于文件路径操作（如提取文件名）
import os
# 从 typing 模块导入 List 类型，用于函数返回值的类型提示
from typing import List
# 从 python-docx 库导入 Document 类，并重命名为 DocxDocument，用于操作 .docx 文件
from docx import Document as DocxDocument
# 从核心模型模块导入 DocumentChunk 数据类，用于封装文档块
from core.models import DocumentChunk
# 从文本清洗模块导入 clean_noise 函数，用于清除文本中的噪声
from cleaners.text_cleaner import clean_noise


# 定义解析 DOCX 文件的函数，接收文件路径，返回 DocumentChunk 列表
def parse_docx(file_path: str) -> List[DocumentChunk]:
    # 初始化一个空列表，用于存储所有的文档块
    chunks = []
    # 使用 python-docx 打开并加载指定的 DOCX 文件
    doc = DocxDocument(file_path)
    # 初始化当前章节标题变量，用于跟踪最近的标题
    current_section = ""

    # 遍历文档中的所有段落（paragraphs 是段落对象列表）
    for para in doc.paragraphs:
        # 获取段落文本并去除首尾空白字符
        text = para.text.strip()
        # 如果段落文本为空（或仅空白），则跳过该段落
        if not text:
            continue
        # 调用 clean_noise 函数清洗当前段落文本，去除噪声
        clean_text = clean_noise(text)
        # 如果清洗后的文本为空，则跳过该段落
        if not clean_text:
            continue

        # 判断块类型：如果清洗后文本长度小于20且不含句号，则视为标题，否则为段落
        chunk_type = "heading" if (len(clean_text) < 20 and "。" not in clean_text) else "paragraph"
        # 如果当前块是标题，则更新当前章节标题为该清洗后文本
        if chunk_type == "heading":
            current_section = clean_text

        # 创建 DocumentChunk 对象，封装当前段落的所有信息
        chunk = DocumentChunk(
            # 清洗后的文本内容
            content=clean_text,
            # 源文件名（从文件路径中提取）
            source_file=os.path.basename(file_path),
            # 如果是标题块则不记录章节路径，否则记录当前章节标题
            section_path=current_section if chunk_type != "heading" else None,
            # 块类型（heading 或 paragraph）
            chunk_type=chunk_type,
            # 原始段落的字符长度（清洗前）
            original_length=len(text),
            # 清洗后段落的字符长度
            clean_length=len(clean_text)
        )
        # 将构造好的块对象添加到结果列表中
        chunks.append(chunk)

    # 返回包含所有文档块的列表
    return chunks