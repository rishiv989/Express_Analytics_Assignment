from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


@dataclass(frozen=True)
class DocumentSection:
    doc_id: str
    title: str
    source: str
    section: str
    content: str
    content_type: str = "html"


def _slug(value: str) -> str:
    return "".join(ch.lower() if ch.isalnum() else "_" for ch in value).strip("_")


def _clean_text(value: str) -> str:
    return value.replace("¶", "").replace("ś", "").strip()


def _clean_soup(html: str) -> BeautifulSoup:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()
    return soup


def _source_from_soup(soup: BeautifulSoup, fallback: str) -> str:
    canonical = soup.find("link", rel="canonical")
    if canonical and canonical.get("href"):
        return str(canonical["href"])
    return fallback


def _title_from_soup(soup: BeautifulSoup, fallback: str) -> str:
    h1 = soup.find("h1")
    if h1:
        return _clean_text(h1.get_text(" ", strip=True))
    if soup.title:
        return _clean_text(soup.title.get_text(" ", strip=True))
    return fallback


def load_html_content(
    html: str,
    source: str,
    doc_id_hint: str,
    fallback_title: str | None = None,
) -> list[DocumentSection]:
    soup = _clean_soup(html)
    resolved_source = _source_from_soup(soup, source)
    title = _title_from_soup(soup, fallback_title or doc_id_hint.replace("_", " ").title())
    parsed = urlparse(resolved_source)
    doc_id = _slug(doc_id_hint or parsed.path or parsed.netloc)

    main = soup.find("main") or soup.body or soup
    sections: list[DocumentSection] = []
    current_heading = title
    current_parts: list[str] = []

    def flush_section() -> None:
        nonlocal current_parts
        content = "\n\n".join(part for part in current_parts if part).strip()
        if content:
            sections.append(
                DocumentSection(
                    doc_id=doc_id,
                    title=title,
                    source=resolved_source,
                    section=current_heading,
                    content=content,
                )
            )
        current_parts = []

    for element in main.find_all(["h1", "h2", "h3", "p", "li", "pre", "code"], recursive=True):
        name = element.name.lower()
        text = _clean_text(element.get_text("\n" if name in {"pre", "code"} else " ", strip=True))
        if not text:
            continue
        if name in {"h1", "h2", "h3"}:
            flush_section()
            current_heading = text
        elif name == "pre":
            current_parts.append(f"```text\n{text}\n```")
        elif name != "code":
            current_parts.append(text)

    flush_section()
    if sections:
        return sections

    body_text = main.get_text("\n", strip=True)
    return [
        DocumentSection(
            doc_id=doc_id,
            title=title,
            source=resolved_source,
            section=title,
            content=body_text,
        )
    ]


def load_html_text(path: Path, source: str | None = None) -> list[DocumentSection]:
    html = path.read_text(encoding="utf-8")
    return load_html_content(
        html=html,
        source=source or path.as_posix(),
        doc_id_hint=path.stem,
        fallback_title=path.stem.replace("_", " ").title(),
    )


def fetch_html(url: str) -> str:
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.text


def load_url(url: str) -> list[DocumentSection]:
    doc_id = _slug(urlparse(url).path.strip("/") or urlparse(url).netloc)
    return load_html_content(
        html=fetch_html(url),
        source=url,
        doc_id_hint=doc_id,
        fallback_title=url,
    )
