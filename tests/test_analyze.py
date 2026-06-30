"""Unit tests for the analytics layer (deterministic, no model needed)."""
from __future__ import annotations

from src.analyze import analyze

EVENTS = [
    {"asset": "LOC-204", "category": "door_fault", "severity": 2, "delay_minutes": 5},
    {"asset": "LOC-204", "category": "brake", "severity": 5, "delay_minutes": 0},
    {"asset": "SET-31", "category": "hvac", "severity": 4, "delay_minutes": 0},
    {"asset": "STN-NORTH", "category": "delay", "severity": 1, "delay_minutes": 12},
    {"asset": "LOC-204", "category": "signalling", "severity": 3, "delay_minutes": 8},
]


def test_totals():
    a = analyze(EVENTS, risk_threshold=4)
    assert a.total_events == 5
    assert a.total_delay_minutes == 25


def test_high_severity_sorted_desc():
    a = analyze(EVENTS, risk_threshold=4)
    sevs = [e["severity"] for e in a.high_severity]
    assert sevs == [5, 4]


def test_recurring_assets_detected():
    a = analyze(EVENTS, risk_threshold=4)
    assert ("LOC-204", 3) in a.recurring_assets


def test_threshold_changes_risk_set():
    a = analyze(EVENTS, risk_threshold=3)
    assert len(a.high_severity) == 3  # severities 5, 4, 3


def test_empty_input_is_safe():
    a = analyze([], risk_threshold=4)
    assert a.total_events == 0
    assert a.avg_severity == 0.0
    assert a.recurring_assets == []
