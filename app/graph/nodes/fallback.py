from __future__ import annotations

from uuid import uuid4

from app.graph.state import GraphState


def fallback(state: GraphState) -> GraphState:
    return {
        "answer": (
            "I could not find sufficient support in the indexed documentation "
            "to answer this question reliably. Please try rephrasing your question "
            "or check that the relevant documentation has been ingested."
        ),
        "citations": [],
        "answer_id": str(uuid4()),
    }
