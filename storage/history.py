from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
HISTORY_FILE = DATA_DIR / "sessions.json"


def load_history() -> list[dict]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not HISTORY_FILE.exists():
        return []
    try:
        with HISTORY_FILE.open("r", encoding="utf-8") as f:
            rows = json.load(f)
        return rows if isinstance(rows, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def add_record(record: dict) -> None:
    rows = load_history()
    record = dict(record)
    record["created_at"] = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
    rows.insert(0, record)
    with HISTORY_FILE.open("w", encoding="utf-8") as f:
        json.dump(rows[:100], f, ensure_ascii=False, indent=2)


def clear_history() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with HISTORY_FILE.open("w", encoding="utf-8") as f:
        json.dump([], f, ensure_ascii=False, indent=2)
