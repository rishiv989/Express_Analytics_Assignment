from __future__ import annotations

from collections import defaultdict

import chromadb

from app.core.config import get_settings
from app.ingestion.embedder import embed_texts


def get_collection():
    settings = get_settings()
    client = chromadb.PersistentClient(path=settings.chroma_path)
    return client.get_or_create_collection(
        name=settings.collection_name,
        metadata={"hnsw:space": "cosine"},
    )


def query_chunks(query: str, top_k: int | None = None) -> list[dict]:
    settings = get_settings()
    collection = get_collection()
    query_embedding = embed_texts([query])[0]
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k or settings.top_k,
        include=["documents", "metadatas", "distances"],
    )

    chunks: list[dict] = []
    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for chunk_id, content, metadata, distance in zip(ids, documents, metadatas, distances):
        item = dict(metadata or {})
        item["chunk_id"] = item.get("chunk_id", chunk_id)
        item["content"] = content
        item["score"] = 1 - float(distance)
        chunks.append(item)
    return chunks


def list_documents() -> list[dict]:
    collection = get_collection()
    results = collection.get(include=["metadatas"])
    grouped: dict[str, dict] = defaultdict(lambda: {"chunk_count": 0})

    for metadata in results.get("metadatas", []):
        if not metadata:
            continue
        doc_id = str(metadata.get("doc_id", "unknown"))
        grouped_doc = grouped[doc_id]
        grouped_doc["doc_id"] = doc_id
        grouped_doc["title"] = metadata.get("title", doc_id)
        grouped_doc["source"] = metadata.get("source", "")
        grouped_doc["ingested_at"] = metadata.get("ingested_at", "")
        grouped_doc["chunk_count"] += 1

    return sorted(grouped.values(), key=lambda item: item["doc_id"])
