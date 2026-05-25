# Doc QA

Semantic document search and Q&A powered by ChromaDB and Claude. Upload PDFs or text files, ask questions in natural language, and get answers with source citations — no hallucination from outside knowledge.

![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-blue?style=flat&logo=python&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector_store-orange?style=flat)
![Claude](https://img.shields.io/badge/Claude-Haiku-blueviolet?style=flat)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat&logo=docker&logoColor=white)

---

## How It Works

```
Upload document
      │
      ▼
Extract text (PDF / TXT / MD)
      │
      ▼
Split into overlapping chunks
      │
      ▼
Embed with sentence-transformers (all-MiniLM-L6-v2)
      │
      ▼
Store vectors in ChromaDB
      │
 User asks question
      │
      ▼
Embed question → vector similarity search
      │
      ▼
Top-k relevant chunks retrieved
      │
      ▼
Claude generates grounded answer with source citations
```

---

## Features

- **Upload** PDF, TXT, or MD files
- **Chunk & embed** documents locally using `sentence-transformers` — no external embedding API needed
- **Vector search** via ChromaDB (persistent local store)
- **Grounded answers** — Claude answers strictly from retrieved excerpts, never from outside knowledge
- **Source citations** — every answer shows which document chunks were used
- **Filter by document** — scope questions to a single file
- **Delete documents** — removes both the file and its vectors from the store
- **Clean UI** — single-page app with dark theme, no framework required
- **Docker ready** — one command to run the full stack

---

## Quick Start

### With Docker
```bash
git clone https://github.com/amanda-dandure/doc-qa.git
cd doc-qa
cp .env.example .env
# Add your Anthropic API key to .env
docker compose up --build
```

### Without Docker
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Add your Anthropic API key to .env
uvicorn app.main:app --reload
```

Open [http://localhost:8000](http://localhost:8000)

Get a free Anthropic API key at [console.anthropic.com](https://console.anthropic.com)

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/documents/upload` | Upload a document (multipart/form-data) |
| `GET` | `/api/documents/` | List all indexed documents |
| `DELETE` | `/api/documents/{doc_id}` | Delete a document and its vectors |
| `POST` | `/api/search/query` | Ask a question, get answer + sources |

Interactive docs at [http://localhost:8000/docs](http://localhost:8000/docs)

### Query request body
```json
{
  "question": "What are the main findings?",
  "doc_id": null
}
```
Set `doc_id` to scope the search to a single document.

---

## Project Structure

```
doc-qa/
├── app/
│   ├── main.py              # FastAPI app, routes, static file serving
│   ├── config.py            # Settings via pydantic-settings
│   ├── schemas.py           # Pydantic request/response models
│   ├── routers/
│   │   ├── documents.py     # Upload, list, delete endpoints
│   │   └── search.py        # Query endpoint
│   └── services/
│       ├── chunker.py       # Text extraction (PDF/TXT) + sliding window chunking
│       ├── embedder.py      # ChromaDB operations (add, query, delete, list)
│       └── qa.py            # Claude API — grounded answer generation
├── static/
│   └── index.html           # Single-page UI
├── uploads/                 # Stored files (gitignored)
├── chroma_db/               # Vector store (gitignored)
├── .env.example
├── docker-compose.yml
└── Dockerfile
```

---

## Technical Highlights

- **RAG pattern** (Retrieval-Augmented Generation) — avoids LLM hallucination by anchoring answers to retrieved document chunks
- **Sliding window chunking** with configurable size and overlap — prevents losing context at chunk boundaries
- **Local embeddings** via `sentence-transformers` — no embedding API cost or rate limits
- **Prompt caching** on the system prompt via `cache_control: ephemeral` — reduces Claude API costs on repeated queries
- **Pydantic v2 settings** — environment config with type validation
- **FastAPI** with automatic OpenAPI docs

---

## Configuration

| Variable | Default | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | required | Your Anthropic API key |
| `CLAUDE_MODEL` | `claude-haiku-4-5-20251001` | Claude model to use |
| `CHUNK_SIZE` | `500` | Words per chunk |
| `CHUNK_OVERLAP` | `50` | Overlapping words between chunks |
| `MAX_RESULTS` | `5` | Number of chunks retrieved per query |
