# @File  :  embeddings.py
"""
V1.5 嵌入模块（兼容层）
供 stores/vector_store.py 调用
"""

from langchain_ollama import OllamaEmbeddings
from core.config import Config


def get_ollama_embeddings():
    """连接远程 Ollama 服务器"""
    print(f"🔗 连接远程 Ollama: {Config.OLLAMA_BASE_URL}")
    return OllamaEmbeddings(
        model=Config.EMBEDDING_MODEL,
        base_url=Config.OLLAMA_BASE_URL,
    )