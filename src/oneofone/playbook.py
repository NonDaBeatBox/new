"""The playbook database — the moat.

Every audit and compass run appends what it learned (technique, kind, why
it works, for which category/audience/city) to one JSONL file. Later runs
for similar shops get those lines injected into their prompts, so the
advice sharpens with every client. Bangkok and the US feed the same file.
"""

from __future__ import annotations

import json
from datetime import date
from typing import List

from .config import Settings
from .schemas import (
    AuditResult,
    Category,
    CompassResult,
    PlaybookEntry,
)


def _append(settings: Settings, entries: List[PlaybookEntry]) -> None:
    if not entries:
        return
    path = settings.playbook_path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for entry in entries:
            f.write(entry.model_dump_json() + "\n")


def load(settings: Settings) -> List[PlaybookEntry]:
    path = settings.playbook_path
    if not path.exists():
        return []
    entries = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                entries.append(PlaybookEntry.model_validate_json(line))
    return entries


def notes_for(settings: Settings, *, category: Category, audience: str) -> str:
    """Compact prompt-injectable lines from past runs for similar shops.

    Match on category first; fall back to loose audience word overlap so a
    'Bangkok office workers' shop still learns from 'office lunch crowd'
    entries. Cap at 12 lines to keep prompts lean.
    """
    entries = load(settings)
    if not entries:
        return ""
    audience_words = {w for w in audience.lower().split() if len(w) > 3}

    def matches(e: PlaybookEntry) -> bool:
        if e.category == category:
            return True
        entry_words = set(e.audience.lower().split())
        return len(audience_words & entry_words) >= 2

    lines = [
        f"- [{e.category.value} / {e.audience} / {e.city}] {e.technique} — {e.why_it_works}"
        for e in entries
        if matches(e)
    ]
    # newest first, capped
    return "\n".join(reversed(lines[-12:])) if lines else ""


def _twin_entries(result: AuditResult | CompassResult) -> List[PlaybookEntry]:
    intake = result.intake
    audience = result.audience.audience
    entries: List[PlaybookEntry] = []
    twin_study = result.twin_study
    if twin_study is None:
        return entries
    for twin in twin_study.twins:
        for t in twin.techniques:
            entries.append(
                PlaybookEntry(
                    day=date.today(),
                    city=intake.city,
                    country=intake.country,
                    category=intake.category,
                    audience=audience,
                    technique=t.technique,
                    kind=t.kind,
                    why_it_works=t.why_it_works,
                    source="twin_study",
                )
            )
    return entries


def learn_from_audit(settings: Settings, result: AuditResult) -> int:
    entries = _twin_entries(result)
    if result.signature:
        for move in result.signature.moves:
            entries.append(
                PlaybookEntry(
                    day=date.today(),
                    city=result.intake.city,
                    country=result.intake.country,
                    category=result.intake.category,
                    audience=result.audience.audience,
                    technique=f"{move.name}: {move.move}",
                    kind="signature_move",
                    why_it_works=move.desire_served,
                    source="signature",
                )
            )
    _append(settings, entries)
    return len(entries)


def learn_from_compass(settings: Settings, result: CompassResult) -> int:
    entries = _twin_entries(result)
    _append(settings, entries)
    return len(entries)
