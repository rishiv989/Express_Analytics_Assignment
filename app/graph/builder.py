from __future__ import annotations

from functools import lru_cache

from langgraph.graph import END, StateGraph

from app.graph.nodes import (
    document_grading,
    fallback,
    generation,
    query_analysis,
    retrieval,
    rewrite_query,
)
from app.graph.router import route_after_grading
from app.graph.state import GraphState


@lru_cache
def build_graph():
    graph = StateGraph(GraphState)

    graph.add_node("query_analysis", query_analysis)
    graph.add_node("retrieve", retrieval)
    graph.add_node("grade_documents", document_grading)
    graph.add_node("rewrite_query", rewrite_query)
    graph.add_node("generate_answer", generation)
    graph.add_node("fallback_response", fallback)

    graph.set_entry_point("query_analysis")
    graph.add_edge("query_analysis", "retrieve")
    graph.add_edge("retrieve", "grade_documents")
    graph.add_conditional_edges(
        "grade_documents",
        route_after_grading,
        {
            "generate": "generate_answer",
            "retry": "rewrite_query",
            "fallback": "fallback_response",
        },
    )
    graph.add_edge("rewrite_query", "retrieve")
    graph.add_edge("generate_answer", END)
    graph.add_edge("fallback_response", END)

    return graph.compile()
