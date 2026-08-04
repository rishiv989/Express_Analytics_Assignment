from __future__ import annotations

from app.ingestion.chunker import Chunk
from app.ingestion.embedder import embed_texts
from app.services.vector_store import get_collection


def index_chunks(chunks: list[Chunk]) -> int:
    if not chunks:
        return 0

    collection = get_collection()
    embeddings = embed_texts([chunk.content for chunk in chunks])
    collection.upsert(
        ids=[chunk.chunk_id for chunk in chunks],
        documents=[chunk.content for chunk in chunks],
        embeddings=embeddings,
        metadatas=[chunk.metadata for chunk in chunks],
    )
    return len(chunks)


def ingest_sections(sections) -> int:
    from app.ingestion.chunker import chunk_sections

    chunks = chunk_sections(sections)
    return index_chunks(chunks)
