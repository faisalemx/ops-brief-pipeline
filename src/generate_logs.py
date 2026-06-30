"""Generate synthetic, free-text Operations Control Center (OCC) log lines.

The point of the demo is to show a *local LLM* turning messy, human-written,
bilingual log entries into clean structured data — so the sample data is
deliberately unstructured and noisy. No real operational data is used.

    python -m src.generate_logs            # writes data/sample_logs.jsonl
    python -m src.generate_logs 80         # custom count
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ASSETS = ["LOC-204", "LOC-118", "SET-31", "SET-12", "STN-CENTRAL", "STN-NORTH"]

TEMPLATES_EN = [
    "{t} - {asset} reported a door fault on arrival, delay approx {d} min.",
    "{t} OCC note: signalling glitch near {asset}, cleared after {d} minutes.",
    "{t} | {asset} HVAC failure, passengers moved, severity high.",
    "{t} minor: {asset} late departure {d}m due to crew changeover.",
    "{t} CRITICAL brake pressure warning on {asset}, service held.",
    "{t} {asset} routine inspection completed, no issues.",
    "{t} track obstruction reported near {asset}, response dispatched.",
]

TEMPLATES_AR = [
    "{t} - {asset} عطل في الباب عند الوصول، تأخير حوالي {d} دقيقة.",
    "{t} ملاحظة المركز: خلل في الإشارات قرب {asset}، تمت المعالجة خلال {d} دقيقة.",
    "{t} | {asset} تأخر في المغادرة {d} دقيقة بسبب تغيير الطاقم.",
]


def _ts(hour: int, minute: int) -> str:
    return f"{hour:02d}:{minute:02d}"


def generate(n: int, seed: int = 7) -> list[dict]:
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        hour = rng.randint(0, 23)
        minute = rng.randint(0, 59)
        asset = rng.choice(ASSETS)
        delay = rng.choice([3, 5, 8, 12, 20, 35])
        pool = TEMPLATES_EN if rng.random() > 0.25 else TEMPLATES_AR
        line = rng.choice(pool).format(t=_ts(hour, minute), asset=asset, d=delay)
        rows.append({"raw": line})
    return rows


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    rows = generate(n)
    out = Path("data/sample_logs.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(rows)} synthetic log lines to {out}")


if __name__ == "__main__":
    main()
