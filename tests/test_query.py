from fastapi.testclient import TestClient

from app.main import app


def test_query_returns_answer_and_sources():
    client = TestClient(app)
    response = client.post(
        "/query",
        json={"question": "How do response models work in FastAPI?"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["answer"]
    assert len(data["sources"]) >= 1
    assert data["answer_id"]
