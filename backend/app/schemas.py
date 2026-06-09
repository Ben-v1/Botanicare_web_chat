from typing import Literal

from pydantic import BaseModel, Field


class ChatHistoryItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1)
    chat_history: list[ChatHistoryItem] = Field(default_factory=list)
    top_k: int | None = Field(default=None, ge=1, le=10)


class SourceChunk(BaseModel):
    file_name: str
    page: int | None = None
    score: float | None = None
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
    mode: Literal["rag", "local_fallback", "no_index"]


class IngestResponse(BaseModel):
    message: str
    files: list[str]
    pages: int
    chunks: int


class HealthResponse(BaseModel):
    status: str
    has_index: bool
    indexed_chunks: int
    knowledge_pdfs: int
    gemini_model: str
    embedding_model: str
