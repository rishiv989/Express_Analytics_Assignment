from __future__ import annotations

from app.graph.state import GraphState


def route_after_grading(state: GraphState) -> str:
    return state["route_decision"]
