from __future__ import annotations

import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
PROFILE_FILE = DATA_DIR / "profile.json"


def default_profile() -> dict:
    return {
        "name": "",
        "stage": "大一",
        "major": "通信工程",
        "focus": "AI产品、FDE、AI Agent",
        "goals": "先就业积累真实业务经验，再寻找创业机会；建立长期竞争力。",
        "skills": "Python、SQL 入门；AI Agent 和大模型应用处于探索阶段。",
        "preferences": "希望建议具体、务实、分阶段，优先考虑中国大陆市场，同时保持全球视野。",
    }


def load_profile() -> dict:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not PROFILE_FILE.exists():
        profile = default_profile()
        save_profile(profile)
        return profile
    try:
        with PROFILE_FILE.open("r", encoding="utf-8") as f:
            loaded = json.load(f)
        merged = default_profile()
        if isinstance(loaded, dict):
            merged.update(loaded)
        return merged
    except (json.JSONDecodeError, OSError):
        return default_profile()


def save_profile(profile: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with PROFILE_FILE.open("w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)
