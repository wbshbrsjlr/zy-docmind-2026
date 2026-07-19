# @file : enhancers/q2q_augmenter.py

# 导入正则表达式模块，用于文本清洗和模式匹配
import re
# 从 typing 模块导入 List 类型，用于类型提示
from typing import List
# 从 langchain_openai 导入 ChatOpenAI 类，用于调用 OpenAI 风格的大语言模型
from langchain_openai import ChatOpenAI
# 从核心模型模块导入 DocumentChunk 数据类，用于封装文档块
from core.models import DocumentChunk


# 定义为单个文档块生成相关问题列表的函数，接收文档块和 LLM 实例，返回问题字符串列表
def generate_questions_for_chunk(chunk: DocumentChunk, llm: ChatOpenAI) -> List[str]:
    # 截取文档块内容的前 800 个字符，作为提示词的上下文（避免超出 token 限制）
    content_preview = chunk.content[:800]
    # 构建发送给 LLM 的提示词，要求生成 3 个简短问题，每行一个且不带编号
    prompt = f"""
请根据以下文档片段，生成 3 个用户可能会问的简短问题（每行一个，不要编号）：
{content_preview}
"""
    # 尝试执行 LLM 调用，捕获可能出现的异常
    try:
        # 调用 LLM 的 invoke 方法，传入提示词，获取响应对象
        response = llm.invoke(prompt)
        # 提取响应内容，去除首尾空白，并按换行符拆分为行
        lines = response.content.strip().split("\n")
        # 初始化空列表，用于存储清洗后的问题
        questions = []
        # 遍历每一行
        for line in lines:
            # 去除当前行的首尾空白
            line = line.strip()
            # 如果行为空，则跳过
            if not line:
                continue
            # 使用正则移除行首的数字序号（如 "1." "2、" 等）
            cleaned = re.sub(r'^\d+[.、]\s*', '', line)
            # 如果清洗后非空，则添加到问题列表
            if cleaned:
                questions.append(cleaned)
        # 最多返回前 5 个问题（防止意外输出过多）
        return questions[:5]
    # 捕获所有异常，打印错误信息并返回空列表
    except Exception as e:
        print(f"⚠️ 生成问题失败: {e}")
        return []


# 定义批量增强文档块的函数，为每个块生成问题并存入 generated_questions 属性
def augment_chunks_with_questions(chunks: List[DocumentChunk], llm: ChatOpenAI) -> List[DocumentChunk]:
    # 获取文档块总数，用于进度显示
    total = len(chunks)
    # 遍历所有文档块，i 为索引，chunk 为当前块对象
    for i, chunk in enumerate(chunks):
        # 打印进度信息，显示当前处理的文件及页码
        if chunk.page_num is not None:
            print(f"  Q2Q {i + 1}/{total}: {chunk.source_file} (第{chunk.page_num}页)")
        else:
            print(f"  Q2Q {i + 1}/{total}: {chunk.source_file}")
        # 如果文档块内容长度小于 20 个字符，则跳过（太短的内容不适合生成问题）
        if len(chunk.content) < 20:
            continue
        # 调用生成问题函数，并将结果赋值给当前块的 generated_questions 属性
        chunk.generated_questions = generate_questions_for_chunk(chunk, llm)
    # 返回增强后的文档块列表（原列表被修改，但为了语义清晰仍返回）
    return chunks