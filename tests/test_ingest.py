from fastapi.testclient import TestClient

import app.api.routes_ingest as routes_ingest
from app.main import app


def test_documents_endpoint_lists_indexed_documents():
    client = TestClient(app)
    response = client.get("/documents")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert data["documents"][0]["chunk_count"] >= 1


def test_ingest_accepts_uploaded_html_file(monkeypatch):
    def fake_index_chunks(chunks):
        return len(chunks)

    monkeypatch.setattr(routes_ingest, "index_chunks", fake_index_chunks)

    client = TestClient(app)
    response = client.post(
        "/ingest",
        files={
            "files": (
                "sample.html",
                "<html><body><main><h1>Sample Docs</h1><p>Uploaded docs content.</p></main></body></html>",
                "text/html",
            )
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["ingested_documents"] == 1
    assert data["chunks_created"] >= 1
    assert data["status"] == "success"
