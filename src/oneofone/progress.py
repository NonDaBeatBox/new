"""The Progress File — a living file each client can open anytime.

v1 keeps it simple and honest: a folder per client under clients/ holding
- intake.yaml       (the latest intake used)
- history.json      (score history, machine-readable)
- progress.md       (the human file: score over time, changes, next moves)
- report.md         (the latest full report)

`1of1 audit` on the same slug appends a new entry: that's the monthly
re-audit. Copy progress.md into the client's Notion/Google Doc until the
dashboard exists.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import List

import yaml

from . import render
from .config import Settings
from .schemas import AuditResult, BusinessIntake, ProgressEntry


def client_dir(settings: Settings, slug: str) -> Path:
    return settings.clients_dir / slug


def load_history(settings: Settings, slug: str) -> List[ProgressEntry]:
    path = client_dir(settings, slug) / "history.json"
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [ProgressEntry.model_validate(item) for item in raw]


def record_audit(
    settings: Settings,
    result: AuditResult,
    changed: List[str] | None = None,
) -> Path:
    """Append this audit to the client's history and rewrite their files.

    Returns the client directory.
    """
    intake = result.intake
    slug = intake.resolved_slug()
    directory = client_dir(settings, slug)
    directory.mkdir(parents=True, exist_ok=True)

    next_moves = list(result.report_card.quick_wins)
    if result.signature:
        next_moves += [f"{m.name} — first step: {m.first_step}" for m in result.signature.moves]

    history = load_history(settings, slug)
    history.append(
        ProgressEntry(
            day=date.today(),
            one_of_one_score=result.report_card.one_of_one_score,
            sameness_score=result.report_card.sameness_score,
            headline=result.report_card.headline,
            changed=changed or [],
            next_moves=next_moves,
        )
    )

    (directory / "history.json").write_text(
        json.dumps([e.model_dump(mode="json") for e in history], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (directory / "intake.yaml").write_text(
        yaml.safe_dump(intake.model_dump(mode="json"), allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    (directory / "progress.md").write_text(
        render.progress_file(intake, history), encoding="utf-8"
    )
    report_md = render.teaser(result) if result.is_teaser else render.full_report(result)
    (directory / "report.md").write_text(report_md, encoding="utf-8")
    return directory


def progress_markdown(settings: Settings, slug: str) -> str:
    """Regenerate the progress markdown for an existing client."""
    directory = client_dir(settings, slug)
    intake_path = directory / "intake.yaml"
    if not intake_path.exists():
        raise FileNotFoundError(
            f"No client named '{slug}' under {settings.clients_dir}/ — run an audit first."
        )
    intake = BusinessIntake.model_validate(
        yaml.safe_load(intake_path.read_text(encoding="utf-8"))
    )
    return render.progress_file(intake, load_history(settings, slug))
