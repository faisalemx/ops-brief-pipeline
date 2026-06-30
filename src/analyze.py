"""Trend and risk detection over structured events.

Pure functions over plain dicts so the analytics are deterministic and unit
tested without touching any model. This is the layer that decides what an
executive actually needs to see.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass


@dataclass
class Analysis:
    total_events: int
    by_category: dict[str, int]
    by_asset: dict[str, int]
    high_severity: list[dict]
    recurring_assets: list[tuple[str, int]]
    total_delay_minutes: int
    avg_severity: float


def analyze(events: list[dict], risk_threshold: int = 4) -> Analysis:
    by_category = Counter(e.get("category", "other") for e in events)
    asset_counter = Counter(e["asset"] for e in events if e.get("asset"))

    high = [e for e in events if int(e.get("severity", 1)) >= risk_threshold]
    high.sort(key=lambda e: int(e.get("severity", 1)), reverse=True)

    recurring = [(a, c) for a, c in asset_counter.most_common() if c >= 2]

    total_delay = sum(int(e.get("delay_minutes", 0) or 0) for e in events)
    avg_sev = (
        sum(int(e.get("severity", 1)) for e in events) / len(events)
        if events
        else 0.0
    )

    return Analysis(
        total_events=len(events),
        by_category=dict(by_category.most_common()),
        by_asset=dict(asset_counter.most_common()),
        high_severity=high,
        recurring_assets=recurring,
        total_delay_minutes=total_delay,
        avg_severity=round(avg_sev, 2),
    )
