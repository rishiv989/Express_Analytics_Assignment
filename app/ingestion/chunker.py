from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from app.ingestion.loaders import DocumentSection


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    content: str
    metadata: dict


def _tokenish_split(text: str) -> list[str]:
    return text.split()


def _join_tokens(tokens: list[str]) -> str:
    return " ".join(tokens).strip()


def chunk_sections(
    sections: list[DocumentSection],
    chunk_size: int = 700,
    overlap: int = 100,
) -> list[Chunk]:
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    chunks: list[Chunk] = []
    ingested_at = datetime.now(timezone.utc).isoformat()
    per_doc_counts: dict[str, int] = {}

    for section in sections:
        tokens = _tokenish_split(section.content)
        if not tokens:
            continue

        start = 0
        while start < len(tokens):
            end = min(start + chunk_size, len(tokens))
            content = _join_tokens(tokens[start:end])
            per_doc_counts[section.doc_id] = per_doc_counts.get(section.doc_id, 0) + 1
            chunk_number = per_doc_counts[section.doc_id]
            chunk_id = f"{section.doc_id}_{chunk_number:03d}"
            chunks.append(
                Chunk(
                    chunk_id=chunk_id,
                    content=content,
                    metadata={
                        "chunk_id": chunk_id,
                        "doc_id": section.doc_id,
                        "title": section.title,
                        "source": section.source,
                        "section": section.section,
                        "content_type": section.content_type,
                        "ingested_at": ingested_at,
                    },
                )
            )
            if end == len(tokens):
                break
            start = max(end - overlap, start + 1)

    return chunks
