from __future__ import annotations

from fastapi import FastAPI

from app.api import routes_documents, routes_feedback, routes_ingest, routes_query


app = FastAPI(
    title="RAG Technical Documentation Assistant",
    description="Self-corrective RAG API for technical documentation.",
    version="0.1.0",
)

app.include_router(routes_documents.router)
app.include_router(routes_feedback.router)
app.include_router(routes_ingest.router)
app.include_router(routes_query.router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
