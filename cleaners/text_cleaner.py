# @file : cleaners/text_cleaner.py
# 导入正则表达式模块，用于文本模式匹配与替换
import re

# 定义清洗噪声的函数，接收原始文本字符串，返回清洗后的字符串
def clean_noise(text: str) -> str:
    # 使用正则替换掉页码标记，如 "第 1 页 / 共 10 页" 或 "第1页/共10页"（允许空格和斜杠变体）
    text = re.sub(r'第\s*\d+\s*页\s*[/|/]\s*共\s*\d+\s*页', '', text)
    # 使用正则替换掉英文页码标记，如 "Page 1 of 10"（不区分大小写）
    text = re.sub(r'Page\s*\d+\s*of\s*\d+', '', text, flags=re.IGNORECASE)
    # 将多个连续换行符（可能中间夹有空白）替换为单个换行符，以规范化段落间距
    text = re.sub(r'\n\s*\n', '\n', text)
    # 返回去除首尾空白字符后的文本
    return text.strip()