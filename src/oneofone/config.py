"""Runtime settings for the 1of1 engine."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

# The smartest widely available Claude model. Requests on it fall back
# server-side to the next-best model if a stage is ever declined
# (disable with ONEOFONE_NO_FALLBACKS=1).
DEFAULT_MODEL = "claude-fable-5"


def _env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class Settings:
    model: str = field(default_factory=lambda: os.environ.get("ONEOFONE_MODEL", DEFAULT_MODEL))
    mock: bool = field(default_factory=lambda: _env_flag("ONEOFONE_MOCK"))
    fallbacks: bool = field(default_factory=lambda: not _env_flag("ONEOFONE_NO_FALLBACKS"))
    max_tokens: int = 16000
    home: Path = field(default_factory=lambda: Path(os.environ.get("ONEOFONE_HOME", ".")))

    @property
    def clients_dir(self) -> Path:
        return self.home / "clients"

    @property
    def playbook_path(self) -> Path:
        return self.home / "playbook" / "playbook.jsonl"

    @property
    def founders_path(self) -> Path:
        return self.home / "founders" / "founders.jsonl"
