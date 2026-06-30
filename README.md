# Ops Brief Pipeline 🌅

An **unattended, fully on-premise** pipeline that turns a day's worth of messy,
bilingual operations logs into a concise **executive morning brief** — optionally
read aloud. It ingests free-text Operations Control Center (OCC) entries, uses a
**local LLM** to extract structured events, detects trends and recurring risks in
plain Python, and has the LLM write a short, auditable narrative for leadership.

No cloud, no API keys, no data egress. Built to run headless on a schedule.

> **Why this exists.** Executives don't want to read 200 raw log lines every
> morning. This shows the pattern I use to compress noisy operational data into a
> decision-ready brief automatically — with the hard numbers computed
> deterministically so the output stays trustworthy.

---

## What it demonstrates

- **LLM structured extraction** — free-text, bilingual (AR/EN) logs → typed JSON
  events via Ollama JSON mode, with validation
- **Deterministic analytics** — trend, risk, and recurring-asset detection in
  pure, unit-tested Python (numbers you can defend)
- **LLM narrative, grounded in facts** — the model only rephrases a computed
  facts block; the facts are appended verbatim for auditability
- **Unattended operation** — single command, headless, schedulable via
  cron / Task Scheduler
- **Optional offline TTS** — a spoken brief with zero cloud dependency

## Pipeline

```mermaid
flowchart LR
    A[Free-text OCC logs<br/>AR / EN] --> B[Extract<br/>local LLM -> JSON events]
    B --> C[Analyze<br/>trends, risks, recurring assets]
    C --> D[Brief<br/>local LLM narrative + facts]
    D --> E[morning_brief.md]
    D -.optional.-> F[morning_brief.wav<br/>offline TTS]
```

## Quick start

```bash
# 1. Install Ollama (https://ollama.com) and pull a model
ollama pull llama3.1:8b

# 2. Set up
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env

# 3. Generate synthetic sample logs (no real data used)
python -m src.generate_logs

# 4. Run the whole pipeline
python -m src.pipeline
```

Outputs land in `output/`:
- `events.json` — the structured events the LLM extracted
- `morning_brief.md` — the executive brief
- `morning_brief.wav` — spoken brief (if `ENABLE_TTS=1` and `pyttsx3` installed)

> 📸 *Add a screenshot of a generated `morning_brief.md` here.*

## Run it on a schedule (unattended)

**Linux/macOS (cron) — every day at 06:00:**
```cron
0 6 * * * cd /path/to/ops-brief-pipeline && .venv/bin/python -m src.pipeline data/raw/$(date +\%F).jsonl
```

**Windows (Task Scheduler):** create a Basic Task that runs
`.venv\Scripts\python.exe -m src.pipeline` daily in this directory.

## Using your own logs

Point the pipeline at any JSONL file with a `"raw"` field per line (plain text
lines also work):

```bash
python -m src.pipeline data/raw/today.jsonl
```

`data/raw/` is git-ignored so real logs never get committed.

## Tests

```bash
pip install pytest
pytest
```

The analytics layer (`analyze.py`) is pure and fully tested; the LLM steps are
thin, isolated wrappers.

## Project layout

```
src/
  config.py        # env-driven configuration
  generate_logs.py # synthetic bilingual OCC log generator
  extract.py       # local-LLM structured extraction (JSON mode) + validation
  analyze.py       # trend / risk / recurring-asset detection (pure, tested)
  brief.py         # facts block + LLM narrative -> markdown brief
  tts.py           # optional offline text-to-speech
  pipeline.py      # orchestrates the full run
tests/
  test_analyze.py
```

## License

MIT. Built as a portfolio demonstration of on-prem, privacy-preserving AI for
operations.
