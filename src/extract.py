"""Turn free-text log lines into structured events using a local LLM.

Uses Ollama's JSON mode so the model returns parseable output. A schema-shaped
prompt plus light validation keeps the structured stream clean enough for
downstream analytics — the same approach used to normalise messy bilingual OCC
logs in production.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass

import ollama

from .config import CONFIG

CATEGORIES = [
    "door_fault",
    "signalling",
    "hvac",
    "brake",
    "delay",
    "obstruction",
    "inspection",
    "other",
]

EXTRACT_SYSTEM = f"""Extract a single structured event from an operations log line.
Return ONLY a JSON object with these fields:
- "time": "HH:MM" if present, else null
- "asset": the asset/station identifier if present, else null
- "category": one of {CATEGORIES}
- "severity": integer 1 (minor) to 5 (critical), your best estimate
- "delay_minutes": integer if a delay is mentioned, else 0
- "summary": a short English summary (translate if the line is Arabic)
Respond with the JSON object only, no prose."""


@dataclass
class Event:
    time: str | None
    asset: str | None
    category: str
    severity: int
    delay_minutes: int
    summary: str

    @staticmethod
    def from_model(obj: dict) -> "Event":
        cat = str(obj.get("category", "other"))
        if cat not in CATEGORIES:
            cat = "other"
        sev = obj.get("severity", 1)
        try:
            sev = max(1, min(5, int(sev)))
        except (TypeError, ValueError):
            sev = 1
        try:
            delay = max(0, int(obj.get("delay_minutes", 0) or 0))
        except (TypeError, ValueError):
            delay = 0
        return Event(
            time=obj.get("time") or None,
            asset=obj.get("asset") or None,
            category=cat,
            severity=sev,
            delay_minutes=delay,
            summary=str(obj.get("summary", "")).strip(),
        )

    def to_dict(self) -> dict:
        return asdict(self)


def extract_one(raw: str) -> Event:
    resp = ollama.chat(
        model=CONFIG.extract_model,
        format="json",
        messages=[
            {"role": "system", "content": EXTRACT_SYSTEM},
            {"role": "user", "content": raw},
        ],
        options={"temperature": 0.0},
    )
    obj = json.loads(resp["message"]["content"])
    return Event.from_model(obj)


def extract_many(raw_lines: list[str]) -> list[Event]:
    events: list[Event] = []
    for line in raw_lines:
        try:
            events.append(extract_one(line))
        except (json.JSONDecodeError, KeyError):
            # Skip lines the model couldn't parse rather than fail the run.
            continue
    return events
