from __future__ import annotations

from app.graph.state import GraphState
from app.services.llm_service import get_llm_service


def query_analysis(state: GraphState) -> GraphState:
    analysis = get_llm_service().analyze_query(state["user_query"])
    return {
        "rewritten_query": analysis["rewritten_query"],
        "query_type": analysis["query_type"],
    }
