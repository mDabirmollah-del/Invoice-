"""Configuration helpers for the orchestrator."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    mode: str = "mock"
    storage_dir: Path = Path("output")
    anthropic_api_key: str | None = None
    elevenlabs_api_key: str | None = None
    runway_api_key: str | None = None
    openai_api_key: str | None = None
    buffer_access_token: str | None = None

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            mode=os.getenv("VIDEO_ORCHESTRATOR_MODE", "mock").strip().lower(),
            storage_dir=Path(os.getenv("VIDEO_ORCHESTRATOR_STORAGE_DIR", "output")),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY") or None,
            elevenlabs_api_key=os.getenv("ELEVENLABS_API_KEY") or None,
            runway_api_key=os.getenv("RUNWAY_API_KEY") or None,
            openai_api_key=os.getenv("OPENAI_API_KEY") or None,
            buffer_access_token=os.getenv("BUFFER_ACCESS_TOKEN") or None,
        )

    @property
    def is_mock(self) -> bool:
        return self.mode == "mock"
