from __future__ import annotations

from typing import Optional, TypedDict


class GraphState(TypedDict, total=False):
    user_query: str
    rewritten_query: str
    query_type: str
    retrieved_chunks: list[dict]
    relevant_chunks: list[dict]
    answer: str
    citations: list[dict]
    answer_id: str
    retry_count: int
    max_retries: int
    route_decision: str
    error: Optional[str]
