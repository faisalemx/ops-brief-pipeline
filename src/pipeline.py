"""End-to-end, unattended pipeline:

    raw logs -> structured events -> analysis -> executive brief (+ optional audio)

Run:
    python -m src.pipeline                      # uses data/sample_logs.jsonl
    python -m src.pipeline data/raw/today.jsonl

Designed to run headless on a schedule (cron / Task Scheduler). Outputs land in
output/ as a timestamp-free, overwrite-on-run brief plus a structured JSON dump.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from rich.console import Console

from .analyze import analyze
from .brief import compose
from .config import CONFIG
from .extract import extract_many
from .tts import speak_to_file

console = Console()


def read_raw(path: Path) -> list[str]:
    lines: list[str] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                lines.append(json.loads(line)["raw"])
            except (json.JSONDecodeError, KeyError):
                lines.append(line)  # tolerate plain-text logs too
    return lines


def run(input_path: Path, out_dir: Path = Path("output")) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)

    console.print(f"[bold]1/4[/bold] Reading logs from {input_path}…")
    raw = read_raw(input_path)
    console.print(f"      {len(raw)} log lines.")

    console.print(
        f"[bold]2/4[/bold] Extracting structured events "
        f"([cyan]{CONFIG.extract_model}[/cyan], local)…"
    )
    events = extract_many(raw)
    (out_dir / "events.json").write_text(
        json.dumps([e.to_dict() for e in events], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    console.print(f"      {len(events)} events parsed.")

    console.print("[bold]3/4[/bold] Analysing trends & risks…")
    analysis = analyze([e.to_dict() for e in events], CONFIG.risk_threshold)
    console.print(
        f"      {len(analysis.high_severity)} high-severity, "
        f"{len(analysis.recurring_assets)} recurring asset(s)."
    )

    console.print(
        f"[bold]4/4[/bold] Writing brief ([cyan]{CONFIG.brief_model}[/cyan], local)…"
    )
    markdown = compose(analysis)
    brief_path = out_dir / "morning_brief.md"
    brief_path.write_text(markdown, encoding="utf-8")

    if CONFIG.enable_tts:
        ok = speak_to_file(markdown, str(out_dir / "morning_brief.wav"))
        console.print(
            "      spoken brief written." if ok else "      [yellow]TTS unavailable (install pyttsx3).[/yellow]"
        )

    console.print(f"[green]Done.[/green] Brief at {brief_path}")
    return brief_path


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/sample_logs.jsonl")
    if not path.exists():
        console.print(
            f"[red]{path} not found.[/red] "
            "Generate sample data first:  [bold]python -m src.generate_logs[/bold]"
        )
        sys.exit(1)
    run(path)


if __name__ == "__main__":
    main()
