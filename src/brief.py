"""Compose an executive morning brief from the analysis.

A deterministic facts block (numbers we can stand behind) is computed in code,
then a local LLM turns it into a concise, executive-ready narrative. The facts
are always appended verbatim so the brief stays auditable even if the model
phrases things loosely.
"""
from __future__ import annotations

import ollama

from .analyze import Analysis
from .config import CONFIG

BRIEF_SYSTEM = """You are writing a short morning operations brief for senior \
executives. Use ONLY the facts provided. Be concise and factual: 4-6 sentences \
covering overall activity, the main risks, and any recurring problem assets. \
Do not invent numbers. End with one clear recommended action."""


def facts_block(a: Analysis) -> str:
    lines = [
        f"- Total events: {a.total_events}",
        f"- Average severity: {a.avg_severity}",
        f"- Total delay minutes: {a.total_delay_minutes}",
        f"- High-severity events (>= threshold): {len(a.high_severity)}",
        f"- Events by category: {a.by_category}",
    ]
    if a.recurring_assets:
        recurring = ", ".join(f"{asset} ({n})" for asset, n in a.recurring_assets)
        lines.append(f"- Recurring assets: {recurring}")
    if a.high_severity:
        top = a.high_severity[0]
        lines.append(
            f"- Most severe: {top.get('summary', '')} "
            f"(asset {top.get('asset')}, severity {top.get('severity')})"
        )
    return "\n".join(lines)


def write_narrative(a: Analysis) -> str:
    facts = facts_block(a)
    resp = ollama.chat(
        model=CONFIG.brief_model,
        messages=[
            {"role": "system", "content": BRIEF_SYSTEM},
            {"role": "user", "content": f"Facts:\n{facts}"},
        ],
        options={"temperature": 0.3},
    )
    return resp["message"]["content"].strip()


def compose(a: Analysis, narrative: str | None = None) -> str:
    """Return the full markdown brief (narrative + auditable facts)."""
    if narrative is None:
        narrative = write_narrative(a)
    return (
        "# Operations Morning Brief\n\n"
        f"{narrative}\n\n"
        "---\n\n"
        "## Underlying facts\n\n"
        f"{facts_block(a)}\n"
    )
