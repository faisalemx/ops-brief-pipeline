"""Optional offline text-to-speech for the spoken brief.

Uses pyttsx3, which drives the OS speech engine locally (no cloud). If pyttsx3
is not installed, this is a no-op so the pipeline still runs.
"""
from __future__ import annotations

import re
from pathlib import Path


def _strip_markdown(text: str) -> str:
    text = re.sub(r"[#>*_`-]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def speak_to_file(markdown: str, out_path: str) -> bool:
    """Render the brief to a .wav file. Returns False if TTS is unavailable."""
    try:
        import pyttsx3
    except ImportError:
        return False

    engine = pyttsx3.init()
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    engine.save_to_file(_strip_markdown(markdown), out_path)
    engine.runAndWait()
    return True
