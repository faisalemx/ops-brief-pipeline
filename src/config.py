"""Environment-driven configuration."""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    ollama_host: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    extract_model: str = os.getenv("EXTRACT_MODEL", "llama3.1:8b")
    brief_model: str = os.getenv("BRIEF_MODEL", "llama3.1:8b")
    risk_threshold: int = int(os.getenv("RISK_THRESHOLD", "4"))
    enable_tts: bool = os.getenv("ENABLE_TTS", "0") == "1"


CONFIG = Config()
