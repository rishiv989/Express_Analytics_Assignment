from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from app.api.schemas import IngestRequest, IngestResponse
from app.ingestion.chunker import chunk_sections
from app.ingestion.indexer import index_chunks
from app.ingestion.loaders import load_html_content, load_url


router = APIRouter(tags=["ingest"])


def _split_form_urls(values: list[str]) -> list[str]:
    urls: list[str] = []
    for value in values:
        urls.extend(part.strip() for part in value.split(",") if part.strip())
    return urls


@router.post("/ingest", response_model=IngestResponse, status_code=201)
async def ingest_documents(request: Request) -> IngestResponse:
    content_type = request.headers.get("content-type", "")
    urls: list[str] = []
    uploaded_files = []

    if content_type.startswith("multipart/form-data"):
        form = await request.form()
        urls = _split_form_urls([str(value) for value in form.getlist("urls")])
        uploaded_files = [value for value in form.getlist("files") if hasattr(value, "read")]
    else:
        payload = await request.json()
        ingest_request = IngestRequest.model_validate(payload)
        urls = ingest_request.urls or []

    if not urls and not uploaded_files:
        raise HTTPException(status_code=400, detail="Provide at least one URL or file to ingest.")

    all_chunks = []
    for url in urls:
        try:
            sections = load_url(url)
            all_chunks.extend(chunk_sections(sections))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Failed to ingest {url}: {exc}") from exc

    for upload in uploaded_files:
        filename = upload.filename or "uploaded_document.html"
        try:
            raw_content = await upload.read()
            html = raw_content.decode("utf-8")
            sections = load_html_content(
                html=html,
                source=f"upload://{filename}",
                doc_id_hint=filename.rsplit(".", 1)[0],
                fallback_title=filename,
            )
            all_chunks.extend(chunk_sections(sections))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Failed to ingest {filename}: {exc}") from exc

    chunks_created = index_chunks(all_chunks)
    return IngestResponse(
        ingested_documents=len(urls) + len(uploaded_files),
        chunks_created=chunks_created,
        status="success",
    )
