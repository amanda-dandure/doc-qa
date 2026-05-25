from pydantic import BaseModel


class DocumentOut(BaseModel):
    id: str
    filename: str
    chunk_count: int


class QueryRequest(BaseModel):
    question: str
    doc_id: str | None = None


class SourceChunk(BaseModel):
    text: str
    filename: str
    chunk_index: int


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
