# RAG Technical Documentation Assistant

A self-corrective RAG system built with LangGraph and FastAPI for the Express Analytics AI/ML Engineer Intern assignment.

## Architecture

LangGraph StateGraph with 6 nodes:

query_analysis -> retrieve -> grade_documents -> [generate_answer | rewrite_query -> retrieve | fallback_response]

The graph stores all data in `GraphState`, including `retry_count`, `max_retries`, `route_decision`, retrieved chunks, relevant chunks, final answer, citations, and feedback-ready `answer_id`.

## Setup

1. Create and activate a virtual environment.

```powershell
python -m virtualenv .venv-local
.\.venv-local\Scripts\Activate.ps1
```

2. Install dependencies.

```powershell
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and fill in your API keys.

```powershell
Copy-Item .env.example .env
```

4. Fetch and ingest the documentation corpus.

```powershell
python scripts/fetch_corpus.py
python scripts/ingest_corpus.py
```

5. Run the API.

```powershell
uvicorn app.main:app --reload
```

## Environment Variables

`LLM_PROVIDER`: `groq` or `openai`

`LLM_MODEL`: optional model override

`GROQ_API_KEY` / `OPENAI_API_KEY`: provider API key

`CHROMA_PATH`: persistent ChromaDB path

`COLLECTION_NAME`: ChromaDB collection name

`TOP_K`: number of retrieved chunks

`MAX_RETRIES`: graph retry cap, default `2`

If no LLM API key is configured, the app uses deterministic local fallbacks so ingestion, retrieval, routing, and API behavior remain testable.

## Design Decisions

**ChromaDB over FAISS**: Easier local persistence and metadata support.

**sentence-transformers**: Free local embeddings with `all-MiniLM-L6-v2`.

**Header-aware chunking**: Technical docs are structured around headings. Splitting there keeps coherent units together vs blind fixed-size splits.

**max_retries=2**: Balances the chance of recovery vs latency. A third retry rarely helps if two already failed.

## Thought Process and Assumptions

The system is designed around the assignment's self-corrective RAG loop: retrieve first, grade the retrieved chunks, and only generate from chunks that passed grading. If no chunks pass grading, the graph rewrites the query and retrieves again until `MAX_RETRIES` is reached, then returns an honest fallback answer.

The corpus is intentionally small and official-docs focused so citations remain easy to inspect. The implementation assumes HTML documentation pages and uploaded HTML/text-like files are the primary ingestion sources for this take-home project.

## Corpus

5 pages of official documentation:

- FastAPI request body
- FastAPI response model
- FastAPI path parameters
- Pydantic models
- LangGraph quickstart

Run `scripts/fetch_corpus.py` to download them.

## API Examples

### POST /query

```bash
curl -X POST http://localhost:8000/query \
-H 'Content-Type: application/json' \
-d '{"question": "How do response models work in FastAPI?"}'
```

```json
{
  "answer": "FastAPI uses the response_model parameter on path operation decorators to validate and shape the output...",
  "sources": [
    {
      "title": "Response Model",
      "source": "https://fastapi.tiangolo.com/tutorial/response-model/",
      "chunk_id": "fastapi_response_model_003"
    }
  ],
  "query_type": "how_to",
  "retry_count": 0,
  "answer_id": "a1b2c3d4-e5f6-..."
}
```

### POST /ingest

```bash
curl -X POST http://localhost:8000/ingest \
-H 'Content-Type: application/json' \
-d '{"urls": ["https://fastapi.tiangolo.com/tutorial/body/"]}'
```

```json
{
  "ingested_documents": 1,
  "chunks_created": 14,
  "status": "success"
}
```

Multipart file uploads are also supported:

```bash
curl -X POST http://localhost:8000/ingest \
-F "files=@docs_page.html"
```

### GET /documents

```bash
curl http://localhost:8000/documents
```

```json
{
  "documents": [
    {
      "doc_id": "fastapi_body",
      "title": "Request Body",
      "source": "https://fastapi.tiangolo.com/tutorial/body/",
      "chunk_count": 14,
      "ingested_at": "2026-05-15T16:00:00Z"
    }
  ],
  "total": 1
}
```

### POST /feedback

```bash
curl -X POST http://localhost:8000/feedback \
-H 'Content-Type: application/json' \
-d '{"answer_id": "a1b2c3d4-e5f6-...", "rating": "up", "comment": "Clear and accurate"}'
```

```json
{"status": "saved"}
```

## Tests

```powershell
pytest
```

The integration tests assume the corpus has already been ingested into ChromaDB.

## What I Would Improve With More Time

- Add hallucination check node that verifies the generated answer is supported by citations
- Add Streamlit UI for interactive testing
- Add conversation memory for follow-up questions
- Switch to MMR retrieval for diversity
- Add web search fallback when the local corpus has no useful results
