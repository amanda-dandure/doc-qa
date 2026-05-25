import uuid

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from app.config import settings

_client: chromadb.PersistentClient | None = None
_collection = None
_ef = SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")


def _get_collection():
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path=settings.chroma_dir)
        _collection = _client.get_or_create_collection(
            name="documents",
            embedding_function=_ef,
        )
    return _collection


def add_chunks(doc_id: str, filename: str, chunks: list[str]) -> int:
    collection = _get_collection()
    ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
    metadatas = [{"doc_id": doc_id, "filename": filename, "chunk_index": i} for i in range(len(chunks))]
    collection.add(documents=chunks, ids=ids, metadatas=metadatas)
    return len(chunks)


def query_chunks(question: str, n_results: int, doc_id: str | None = None) -> list[dict]:
    collection = _get_collection()
    where = {"doc_id": doc_id} if doc_id else None
    results = collection.query(
        query_texts=[question],
        n_results=min(n_results, collection.count() or 1),
        where=where,
    )
    chunks = []
    for text, meta in zip(results["documents"][0], results["metadatas"][0]):
        chunks.append({"text": text, "filename": meta["filename"], "chunk_index": meta["chunk_index"]})
    return chunks


def delete_doc(doc_id: str) -> None:
    collection = _get_collection()
    existing = collection.get(where={"doc_id": doc_id})
    if existing["ids"]:
        collection.delete(ids=existing["ids"])


def list_docs() -> list[dict]:
    collection = _get_collection()
    all_items = collection.get(include=["metadatas"])
    seen: dict[str, dict] = {}
    for meta in all_items["metadatas"]:
        doc_id = meta["doc_id"]
        if doc_id not in seen:
            seen[doc_id] = {"id": doc_id, "filename": meta["filename"], "chunk_count": 0}
        seen[doc_id]["chunk_count"] += 1
    return list(seen.values())
