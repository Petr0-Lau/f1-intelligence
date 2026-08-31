from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = ROOT / "backend" / "data" / "f1.db"


def db_path() -> Path:
    return Path(os.environ.get("F1_DB_PATH", str(DEFAULT_DB_PATH))).expanduser()


def _positive_int(name: str, default: int, maximum: int) -> int:
    try:
        return max(0, min(int(os.environ.get(name, default)), maximum))
    except ValueError:
        return default


def _positive_float(name: str, default: float, maximum: float) -> float:
    try:
        return max(1.0, min(float(os.environ.get(name, default)), maximum))
    except ValueError:
        return default


def _boolean(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class AISettings:
    provider: str = "heuristic"
    api_key: str = field(default="", repr=False)
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4o-mini"
    timeout_seconds: float = 30.0
    max_retries: int = 1
    max_completion_tokens: int = 2048
    json_mode: bool = True
    reasoning_split: bool = False

    @property
    def enabled(self) -> bool:
        return self.provider == "openai_compatible" and bool(self.api_key)


def ai_settings() -> AISettings:
    api_key = os.environ.get("AI_PROVIDER_API_KEY", "").strip()
    provider = os.environ.get("AI_PROVIDER", "openai_compatible" if api_key else "heuristic").strip().lower()
    return AISettings(
        provider=provider,
        api_key=api_key,
        base_url=os.environ.get("AI_PROVIDER_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/"),
        model=os.environ.get("AI_PROVIDER_MODEL", "gpt-4o-mini").strip(),
        timeout_seconds=_positive_float("AI_PROVIDER_TIMEOUT_SECONDS", 30.0, 120.0),
        max_retries=_positive_int("AI_PROVIDER_MAX_RETRIES", 1, 3),
        max_completion_tokens=_positive_int("AI_PROVIDER_MAX_COMPLETION_TOKENS", 2048, 8192),
        json_mode=_boolean("AI_PROVIDER_JSON_MODE", True),
        reasoning_split=_boolean("AI_PROVIDER_REASONING_SPLIT", False),
    )
