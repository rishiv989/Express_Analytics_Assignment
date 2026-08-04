from importlib import import_module

from app.graph.builder import build_graph


def test_empty_retrieval_retries_then_falls_back(monkeypatch):
    retrieval_module = import_module("app.graph.nodes.retrieval")

    def fake_query_chunks(query, top_k=None):
        return []

    monkeypatch.setattr(retrieval_module, "query_chunks", fake_query_chunks)
    build_graph.cache_clear()

    graph = build_graph()
    result = graph.invoke(
        {
            "user_query": "How does an unknown framework feature work?",
            "retry_count": 0,
            "max_retries": 2,
        }
    )

    assert result["retry_count"] == 2
    assert result["route_decision"] == "fallback"
    assert result["citations"] == []
    assert "could not find sufficient support" in result["answer"].lower()

    build_graph.cache_clear()
