from __future__ import annotations

from uuid import uuid4

from app.graph.state import GraphState
from app.services.llm_service import get_llm_service


def _format_chunks(chunks: list[dict]) -> str:
    formatted = []
    for index, chunk in enumerate(chunks, start=1):
        formatted.append(
            "\n".join(
                [
                    f"[{index}] {chunk.get('title', 'Untitled')} - {chunk.get('section', '')}",
                    f"Source: {chunk.get('source', '')}",
                    chunk.get("content", ""),
                ]
            )
        )
    return "\n\n---\n\n".join(formatted)


def generation(state: GraphState) -> GraphState:
    relevant_chunks = state.get("relevant_chunks", [])
    formatted_chunks = _format_chunks(relevant_chunks)
    answer = get_llm_service().generate_answer(state["user_query"], formatted_chunks)
    citations = [
        {
            "title": chunk.get("title", ""),
            "source": chunk.get("source", ""),
            "chunk_id": chunk.get("chunk_id", ""),
        }
        for chunk in relevant_chunks
    ]
    return {
        "answer": answer,
        "citations": citations,
        "answer_id": str(uuid4()),
    }
