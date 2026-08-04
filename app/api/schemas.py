from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=5, max_length=1000)
    session_id: str | None = None


class SourceCitation(BaseModel):
    title: str
    source: str
    chunk_id: str


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceCitation]
    query_type: str
    retry_count: int
    answer_id: str


class IngestRequest(BaseModel):
    urls: list[str] | None = None


class IngestResponse(BaseModel):
    ingested_documents: int
    chunks_created: int
    status: str


class DocumentInfo(BaseModel):
    doc_id: str
    title: str
    source: str
    chunk_count: int
    ingested_at: str


class DocumentsResponse(BaseModel):
    documents: list[DocumentInfo]
    total: int


class FeedbackRequest(BaseModel):
    answer_id: str
    rating: Literal["up", "down"]
    comment: str | None = None


class FeedbackResponse(BaseModel):
    status: str
