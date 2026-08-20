"""Runtime settings for the 1of1 engine."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_MODEL = "claude-opus-5"


def _env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class Settings:
    model: str = field(default_factory=lambda: os.environ.get("ONEOFONE_MODEL", DEFAULT_MODEL))
    mock: bool = field(default_factory=lambda: _env_flag("ONEOFONE_MOCK"))
    max_tokens: int = 16000
    home: Path = field(default_factory=lambda: Path(os.environ.get("ONEOFONE_HOME", ".")))

    @property
    def clients_dir(self) -> Path:
        return self.home / "clients"

    @property
    def playbook_path(self) -> Path:
        return self.home / "playbook" / "playbook.jsonl"
