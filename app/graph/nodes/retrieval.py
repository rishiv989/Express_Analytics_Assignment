from __future__ import annotations

from app.graph.state import GraphState
from app.services.vector_store import query_chunks


def retrieval(state: GraphState) -> GraphState:
    query = state.get("rewritten_query") or state["user_query"]
    chunks = query_chunks(query)

    updates: GraphState = {"retrieved_chunks": chunks}
    if not chunks:
        updates["route_decision"] = "fallback"
    return updates
