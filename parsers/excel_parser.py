# @file : parsers/excel_parser.py
# 导入操作系统接口模块，用于文件和路径操作（如提取文件名）
import os
# 从 typing 模块导入 List 类型，用于函数返回值的类型提示
from typing import List
# 从 openpyxl 库导入 load_workbook 函数，用于加载 Excel 工作簿
from openpyxl import load_workbook
# 从核心模型模块导入 DocumentChunk 数据类，用于封装文档块
from core.models import DocumentChunk
# 从文本清洗模块导入 clean_noise 函数，用于清除文本中的噪声
from cleaners.text_cleaner import clean_noise


# 定义解析 Excel 文件的函数，接收文件路径，返回 DocumentChunk 列表
def parse_excel(file_path: str) -> List[DocumentChunk]:
    # 初始化一个空列表，用于存储所有的文档块
    chunks = []
    # 使用 openpyxl 以只读模式加载指定的 Excel 工作簿（read_only=True 可优化内存占用）
    wb = load_workbook(file_path, read_only=True)

    # 遍历工作簿中的每一个工作表（worksheets 属性返回所有工作表对象）
    for sheet in wb.worksheets:
        # 获取当前工作表的名称
        sheet_name = sheet.title
        # 初始化行号计数器（从0开始，后续在循环开始时递增）
        row_num = 0
        # 遍历当前工作表的每一行，values_only=True 表示只获取单元格的值（不包含样式等）
        for row in sheet.iter_rows(values_only=True):
            # 行号递增（从1开始计数）
            row_num += 1
            # 将当前行的所有非空单元格转换为字符串，并组成列表
            cells = [str(cell) for cell in row if cell is not None]
            # 如果该行所有单元格均为空，则跳过该行
            if not cells:
                continue
            # 将单元格列表格式化为 Markdown 表格的一行，如 "| 值1 | 值2 | 值3 |"
            table_row = "| " + " | ".join(cells) + " |"
            # 调用 clean_noise 清洗当前表格行文本，去除噪声
            clean_text = clean_noise(table_row)
            # 如果清洗后的文本为空，则跳过该行
            if not clean_text:
                continue
            # 创建 DocumentChunk 对象，封装当前 Excel 行的所有信息
            chunk = DocumentChunk(
                # 清洗后的文本内容（表格行格式）
                content=clean_text,
                # 源文件名（从文件路径中提取）
                source_file=os.path.basename(file_path),
                # 页码/行号：此处以行号作为类似页码的标识（便于追踪位置）
                page_num=row_num,
                # 章节路径：记录当前工作表名称，便于溯源
                section_path=f"Sheet: {sheet_name}",
                # 块类型固定为表格（因为 Excel 数据以表格行呈现）
                chunk_type="table",
                # 原始表格行的字符长度（清洗前）
                original_length=len(table_row),
                # 清洗后文本的字符长度
                clean_length=len(clean_text)
            )
            # 将构造好的块对象添加到结果列表中
            chunks.append(chunk)

    # 返回包含所有文档块（每行对应一个块）的列表
    return chunks