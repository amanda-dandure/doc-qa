import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile

from app.config import settings
from app.schemas import DocumentOut
from app.services.chunker import chunk_text, extract_text
from app.services.embedder import add_chunks, delete_doc, list_docs

router = APIRouter()

ALLOWED_TYPES = {"application/pdf", "text/plain", "text/markdown"}
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}


@router.post("/upload", response_model=DocumentOut, status_code=201)
async def upload_document(file: UploadFile):
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}. Use PDF, TXT, or MD.")

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    text = extract_text(file_bytes, file.filename)
    if not text.strip():
        raise HTTPException(status_code=422, detail="No readable text found in the document.")

    chunks = chunk_text(text, settings.chunk_size, settings.chunk_overlap)
    doc_id = str(uuid.uuid4())
    count = add_chunks(doc_id, file.filename, chunks)

    upload_path = Path(settings.upload_dir)
    upload_path.mkdir(exist_ok=True)
    (upload_path / f"{doc_id}{ext}").write_bytes(file_bytes)

    return DocumentOut(id=doc_id, filename=file.filename, chunk_count=count)


@router.get("/", response_model=list[DocumentOut])
def get_documents():
    return list_docs()


@router.delete("/{doc_id}", status_code=204)
def remove_document(doc_id: str):
    delete_doc(doc_id)
    for f in Path(settings.upload_dir).glob(f"{doc_id}.*"):
        f.unlink(missing_ok=True)
