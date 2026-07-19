import fitz
import pymupdf4llm

# 测试 1: 直接用 pymupdf 提取
doc = fitz.open("./docs/销售报表.pdf")
for i, page in enumerate(doc):
    text = page.get_text()
    print(f"=== pymupdf 第{i+1}页 ===\n{text[:200]}\n")

# 测试 2: 用 pymupdf4llm 转 Markdown
md_text = pymupdf4llm.to_markdown("./docs/销售报表.pdf")
print("=== pymupdf4llm 输出 ===\n", md_text[:500])