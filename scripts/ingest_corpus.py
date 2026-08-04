from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.ingestion.chunker import chunk_sections
from app.ingestion.indexer import index_chunks
from app.ingestion.loaders import load_html_text


RAW_DIR = Path("data/raw")


def ingest_raw_directory(raw_dir: Path = RAW_DIR) -> tuple[int, int]:
    html_files = sorted(raw_dir.glob("*.html"))
    all_chunks = []

    for path in html_files:
        sections = load_html_text(path)
        chunks = chunk_sections(sections)
        all_chunks.extend(chunks)
        print(f"Prepared {len(chunks)} chunks from {path}")

    indexed_count = index_chunks(all_chunks)
    return len(html_files), indexed_count


def main() -> None:
    document_count, chunk_count = ingest_raw_directory()
    print(f"Ingested {document_count} documents")
    print(f"Indexed {chunk_count} chunks")


if __name__ == "__main__":
    main()
