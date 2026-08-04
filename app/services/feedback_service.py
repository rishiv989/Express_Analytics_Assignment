from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


FEEDBACK_PATH = Path("data/feedback/feedback.jsonl")


def save_feedback(answer_id: str, rating: str, comment: str | None = None) -> None:
    FEEDBACK_PATH.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "answer_id": answer_id,
        "rating": rating,
        "comment": comment,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    with FEEDBACK_PATH.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")
