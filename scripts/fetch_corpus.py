from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlparse

import requests


RAW_DIR = Path("data/raw")

CORPUS_URLS = [
    ("https://fastapi.tiangolo.com/tutorial/body/", None),
    ("https://fastapi.tiangolo.com/tutorial/response-model/", None),
    ("https://fastapi.tiangolo.com/tutorial/path-params/", None),
    ("https://docs.pydantic.dev/latest/concepts/models/", None),
    ("https://docs.langchain.com/oss/python/langgraph/quickstart", "langgraph_tutorials_introduction"),
]


def slug_from_url(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path.strip("/").replace("/", "_")
    slug = path or parsed.netloc
    return re.sub(r"[^a-zA-Z0-9_]+", "_", slug).strip("_").lower()


def fetch_url(url: str, filename_slug: str | None = None) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    output_path = RAW_DIR / f"{filename_slug or slug_from_url(url)}.html"
    output_path.write_text(response.text, encoding="utf-8")
    return output_path


def main() -> None:
    for url, filename_slug in CORPUS_URLS:
        output_path = fetch_url(url, filename_slug)
        print(f"Saved {url} -> {output_path}")


if __name__ == "__main__":
    main()
