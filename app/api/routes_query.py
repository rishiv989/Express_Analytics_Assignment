from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.api.schemas import QueryRequest, QueryResponse
from app.core.config import get_settings
from app.graph.builder import build_graph


router = APIRouter(tags=["query"])


@router.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest) -> QueryResponse:
    try:
        settings = get_settings()
        initial_state = {
            "user_query": request.question,
            "retry_count": 0,
            "max_retries": settings.max_retries,
        }
        result = build_graph().invoke(initial_state)
        return QueryResponse(
            answer=result["answer"],
            sources=result.get("citations", []),
            query_type=result.get("query_type", "unknown"),
            retry_count=result.get("retry_count", 0),
            answer_id=result["answer_id"],
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
