from __future__ import annotations

import json
import re
from functools import lru_cache

from groq import Groq
from openai import OpenAI

from app.core.config import get_settings


STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "be",
    "do",
    "does",
    "for",
    "from",
    "how",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "to",
    "what",
    "when",
    "with",
}


def _extract_json(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def _keywords(text: str) -> set[str]:
    words = re.findall(r"[a-zA-Z_][a-zA-Z0-9_]{2,}", text.lower())
    return {word for word in words if word not in STOPWORDS}


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def _chat(self, prompt: str, temperature: float = 0) -> str | None:
        api_key = self.settings.active_api_key
        if not api_key:
            return None

        messages = [{"role": "user", "content": prompt}]
        if self.settings.llm_provider == "openai":
            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model=self.settings.active_model,
                messages=messages,
                temperature=temperature,
            )
        else:
            client = Groq(api_key=api_key)
            response = client.chat.completions.create(
                model=self.settings.active_model,
                messages=messages,
                temperature=temperature,
            )
        return response.choices[0].message.content or ""

    def analyze_query(self, user_query: str) -> dict:
        prompt = f"""
You are a query optimizer for a technical documentation search system.

Given this user question: {user_query}

1. Rewrite it as a precise, retrieval-friendly query (no filler words, add
library/framework context if missing).
2. Classify it as one of: conceptual, how_to, troubleshooting, api_reference

Return ONLY valid JSON:
{{"rewritten_query": "...", "query_type": "..."}}
""".strip()
        response = self._chat(prompt)
        if response:
            return _extract_json(response)

        lowered = user_query.lower()
        if any(word in lowered for word in ["error", "fail", "bug", "traceback"]):
            query_type = "troubleshooting"
        elif any(word in lowered for word in ["how", "setup", "create", "use"]):
            query_type = "how_to"
        elif any(word in lowered for word in ["parameter", "method", "class", "function"]):
            query_type = "api_reference"
        else:
            query_type = "conceptual"
        return {"rewritten_query": user_query.strip(), "query_type": query_type}

    def grade_chunk(self, question: str, chunk_content: str) -> dict:
        prompt = f"""
You are grading whether a document chunk is relevant to a question.

Question: {question}

Document chunk:
{chunk_content}

Is this chunk relevant to answering the question?

Return ONLY valid JSON: {{"grade": "relevant" or "irrelevant",
"reason": "one sentence"}}
""".strip()
        response = self._chat(prompt)
        if response:
            return _extract_json(response)

        overlap = _keywords(question) & _keywords(chunk_content)
        grade = "relevant" if len(overlap) >= 2 else "irrelevant"
        reason = "Keyword overlap indicates the chunk may answer the question." if overlap else "No meaningful keyword overlap."
        return {"grade": grade, "reason": reason}

    def rewrite_query(self, user_query: str, failed_chunk_titles: str) -> str:
        prompt = f"""
The following query failed to retrieve useful documentation:

Original query: {user_query}

The retrieved chunks that were not useful:
{failed_chunk_titles}

Rewrite the query using different keywords or phrasing to improve retrieval.
Return ONLY the new query string, nothing else.
""".strip()
        response = self._chat(prompt)
        if response:
            return response.strip().strip('"')
        return f"{user_query} technical documentation examples parameters usage"

    def generate_answer(self, user_query: str, formatted_chunks: str) -> str:
        prompt = f"""
Answer the question using ONLY the document excerpts below.
If the excerpts do not fully answer the question, say so.
Include source references at the end.

Question: {user_query}

Document excerpts:
{formatted_chunks}

Provide a clear, accurate answer with source citations.
""".strip()
        response = self._chat(prompt, temperature=0.2)
        if response:
            return response.strip()

        excerpt = formatted_chunks[:1200].strip()
        return (
            "I found relevant documentation, but no LLM API key is configured. "
            "Here is the most relevant grounded excerpt to review:\n\n"
            f"{excerpt}"
        )


@lru_cache
def get_llm_service() -> LLMService:
    return LLMService()
