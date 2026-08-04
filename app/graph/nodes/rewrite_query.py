from __future__ import annotations

from app.graph.state import GraphState
from app.services.llm_service import get_llm_service


def rewrite_query(state: GraphState) -> GraphState:
    failed_titles = "\n".join(
        f"- {chunk.get('title', 'Untitled')} / {chunk.get('section', 'Unknown section')}"
        for chunk in state.get("retrieved_chunks", [])
    )
    rewritten_query = get_llm_service().rewrite_query(state["user_query"], failed_titles)
    return {
        "rewritten_query": rewritten_query,
        "retry_count": state.get("retry_count", 0) + 1,
    }
