from __future__ import annotations

from app.graph.state import GraphState
from app.services.llm_service import get_llm_service


def document_grading(state: GraphState) -> GraphState:
    llm = get_llm_service()
    graded_chunks: list[dict] = []

    for chunk in state.get("retrieved_chunks", []):
        grade = llm.grade_chunk(state["user_query"], chunk["content"])
        enriched = dict(chunk)
        enriched["grade"] = grade.get("grade", "irrelevant")
        enriched["grade_reason"] = grade.get("reason", "")
        graded_chunks.append(enriched)

    relevant_chunks = [chunk for chunk in graded_chunks if chunk["grade"] == "relevant"]

    if relevant_chunks:
        route_decision = "generate"
    elif state.get("retry_count", 0) < state.get("max_retries", 2):
        route_decision = "retry"
    else:
        route_decision = "fallback"

    return {"relevant_chunks": relevant_chunks, "route_decision": route_decision}
