# @file : core/models.py
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    content: str = Field(description="切片文本内容")
    source_file: str = Field(description="来源文件路径")
    page_num: Optional[int] = Field(default=None, description="页码或行号")
    section_path: Optional[str] = Field(default=None, description="章节层级路径")
    chunk_type: str = Field(default="paragraph", description="内容类型")
    original_length: int = Field(default=0, description="清洗前字符数")
    clean_length: int = Field(default=0, description="清洗后字符数")
    parent_id: Optional[str] = Field(default=None, description="父级切片ID")
    child_ids: List[str] = Field(default_factory=list, description="子级切片ID列表")
    generated_questions: List[str] = Field(default_factory=list, description="Q2Q预生成问题")
    tags: List[str] = Field(default_factory=list, description="关键词标签")
    summary: Optional[str] = Field(default=None, description="一句话摘要")
    entities: List[str] = Field(default_factory=list, description="命名实体列表")


class ChunkWithEmbedding(BaseModel):
    chunk: DocumentChunk
    embedding: List[float]
    metadata: Dict[str, Any]