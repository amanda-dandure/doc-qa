from fastapi import APIRouter, HTTPException

from app.config import settings
from app.schemas import QueryRequest, QueryResponse, SourceChunk
from app.services.embedder import query_chunks
from app.services.qa import generate_answer

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
def query(payload: QueryRequest):
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    chunks = query_chunks(payload.question, settings.max_results, payload.doc_id)
    if not chunks:
        raise HTTPException(
            status_code=404,
            detail="No documents found. Upload at least one document before querying.",
        )

    answer = generate_answer(payload.question, chunks)
    sources = [SourceChunk(**c) for c in chunks]
    return QueryResponse(answer=answer, sources=sources)
