# generate_test_files.py
"""
生成 3 种格式的测试文档，用于验证 V1.5 的多格式解析能力
"""

import os
from docx import Document
from openpyxl import Workbook
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from fpdf import FPDF
import os

# 确保 docs 目录存在
os.makedirs("./docs", exist_ok=True)


def create_word_doc():
    """生成 Word 测试文档（如果你已有，可跳过）"""
    path = "./docs/技术白皮书.docx"
    if os.path.exists(path):
        print(f"⏭️ Word 文档已存在: {path}")
        return

    doc = Document()
    doc.add_heading("DocMind V1.5 技术白皮书", level=1)
    doc.add_paragraph("DocMind 是一款面向企业的智能文档分析助手，V1.5 版本新增了 OCR、表格识别等功能。")
    doc.add_heading("核心技术", level=2)
    doc.add_paragraph("1. 大语言模型：DeepSeek-v4-flash")
    doc.add_paragraph("2. 向量嵌入：Qwen3-embedding")
    doc.save(path)
    print(f"✅ 生成 Word: {path}")


def create_pdf_with_table():
    path = "./docs/销售报表.pdf"
    if os.path.exists(path):
        print(f"⏭️ PDF 已存在: {path}")
        return

    pdf = FPDF()
    pdf.add_page()

    # 添加中文字体（使用系统自带的中文字体）
    pdf.add_font("SimSun", "", "C:/Windows/Fonts/simsun.ttc")
    pdf.set_font("SimSun", size=14)

    # 标题
    pdf.cell(200, 10, "2026 Q2 销售报表", ln=True, align="C")

    # 正文
    pdf.set_font("SimSun", size=12)
    pdf.cell(200, 10, "本季度总营收 3.2 亿元，同比增长 15%。", ln=True)
    pdf.cell(200, 10, "华东地区贡献 1.8 亿元，华南地区贡献 0.9 亿元。", ln=True)

    pdf.ln(5)

    # 表头
    pdf.set_font("SimSun", size=11)
    pdf.cell(40, 10, "产品线", border=1)
    pdf.cell(40, 10, "Q1营收", border=1)
    pdf.cell(40, 10, "Q2营收", border=1)
    pdf.cell(40, 10, "增长率", border=1)
    pdf.ln()

    # 表格数据
    data = [
        ("智能助手", "1.2亿", "1.5亿", "+25%"),
        ("文档解析", "0.8亿", "0.9亿", "+12.5%"),
        ("数据中台", "0.6亿", "0.8亿", "+33%"),
    ]
    for row in data:
        for col in row:
            pdf.cell(40, 10, col, border=1)
        pdf.ln()

    pdf.output(path)
    print(f"✅ 生成 PDF: {path}")

def create_excel_file():
    """生成 Excel 测试文档，包含多张 Sheet 和表格数据"""
    path = "./docs/财务数据.xlsx"
    if os.path.exists(path):
        print(f"⏭️ Excel 已存在: {path}")
        return

    wb = Workbook()

    # Sheet1: 月度营收
    ws1 = wb.active
    ws1.title = "月度营收"
    ws1.append(["月份", "产品A", "产品B", "产品C"])
    months = ["1月", "2月", "3月", "4月", "5月", "6月"]
    data_a = [120, 135, 150, 165, 180, 200]
    data_b = [80, 85, 90, 95, 100, 110]
    data_c = [60, 65, 70, 75, 80, 85]
    for i, m in enumerate(months):
        ws1.append([m, data_a[i], data_b[i], data_c[i]])

    # Sheet2: 年度汇总
    ws2 = wb.create_sheet("年度汇总")
    ws2.append(["指标", "Q1", "Q2", "上半年合计"])
    ws2.append(["总营收", "850万", "920万", "1770万"])
    ws2.append(["净利润", "120万", "135万", "255万"])

    wb.save(path)
    print(f"✅ 生成 Excel: {path}")


if __name__ == "__main__":
    create_word_doc()

    create_pdf_with_table()
    create_excel_file()
    print("\n🎯 所有测试文档已生成在 ./docs/ 目录")
    print("📄 文件列表:")
    for f in os.listdir("./docs"):
        print(f"  - {f}")