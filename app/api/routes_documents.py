from __future__ import annotations

from fastapi import APIRouter

from app.api.schemas import DocumentsResponse
from app.services.vector_store import list_documents


router = APIRouter(tags=["documents"])


@router.get("/documents", response_model=DocumentsResponse)
async def get_documents() -> DocumentsResponse:
    documents = list_documents()
    return DocumentsResponse(documents=documents, total=len(documents))
