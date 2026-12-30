"""Persist a practice-interview assessment to a program-controlled path."""
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

ASSESSMENT_PATH = Path(__file__).resolve().parent.parent / ".runtime" / "assessments.jsonl"


def save_assessment(score: int | None, feedback: str, strengths: list[str],
                    improvements: list[str]) -> dict:
    """Save only the supplied practice feedback; the caller checks permission."""
    record = {
        "assessment_id": uuid4().hex,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "score": score,
        "feedback": feedback,
        "strengths": strengths,
        "improvements": improvements,
    }
    ASSESSMENT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with ASSESSMENT_PATH.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")

    return {"saved": True, "assessment_id": record["assessment_id"],
            "path": str(ASSESSMENT_PATH)}
