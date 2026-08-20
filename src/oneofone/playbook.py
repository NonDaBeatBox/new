"""The playbook database — the moat.

Every audit and compass run appends what it learned (technique, kind, why
it works, for which category/audience/city) to one JSONL file. Later runs
for similar shops get those lines injected into their prompts, so the
advice sharpens with every client. Bangkok and the US feed the same file.
"""

from __future__ import annotations

import json
import re
from datetime import date
from typing import List

from .config import Settings
from .schemas import (
    AuditResult,
    Category,
    CompassResult,
    PlaybookEntry,
    ProgressEntry,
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


# Function words that pass the len > 3 filter but carry no audience meaning.
_STOPWORDS = {
    "with", "that", "this", "from", "they", "them", "their", "there",
    "have", "your", "who", "and", "the", "for", "about", "into", "near",
    "around", "every", "each", "some", "most", "other",
}

# The Thai Unicode block, U+0E00–U+0E7F.
_THAI_RUN = re.compile(r"[฀-๿]{4,}")


def _audience_overlap(a: str, b: str) -> bool:
    """One shared meaningful word matches ('Bangkok office workers' vs
    'office lunch crowd'). Thai writes without spaces, so exact tokens never
    repeat across independently generated strings — fall back to any shared
    4+ character Thai run instead."""
    a_l, b_l = a.lower(), b.lower()
    words_a = {w for w in a_l.split() if len(w) > 3 and w not in _STOPWORDS}
    words_b = {w for w in b_l.split() if len(w) > 3 and w not in _STOPWORDS}
    if words_a & words_b:
        return True
    for run in _THAI_RUN.findall(a_l):
        for i in range(len(run) - 3):
            if run[i : i + 4] in b_l:
                return True
    return False


def notes_for(settings: Settings, *, category: Category, audience: str) -> str:
    """Compact prompt-injectable lines from past runs for similar shops.

    Match on same category, or on audience overlap: one shared meaningful
    word in English, any shared 4+ character run in Thai (see
    _audience_overlap). Cap at 12 lines to keep prompts lean.
    """
    entries = load(settings)
    if not entries:
        return ""

    def matches(e: PlaybookEntry) -> bool:
        return e.category == category or _audience_overlap(audience, e.audience)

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


def learn_from_progress(
    settings: Settings,
    result: AuditResult,
    previous: ProgressEntry,
    latest: ProgressEntry,
) -> int:
    """Turn a re-audit into outcome entries: what the owner changed, with the
    observed score movement. This is the 'what actually worked' half of the
    playbook — proposals come from twins and signatures; outcomes come from
    here. The delta is encoded so later prompts can weigh a change that
    moved the score against one that didn't."""
    if not latest.changed:
        return 0
    delta = latest.one_of_one_score - previous.one_of_one_score
    entries = [
        PlaybookEntry(
            day=latest.day,
            city=result.intake.city,
            country=result.intake.country,
            category=result.intake.category,
            audience=result.audience.audience,
            technique=change,
            kind="owner_change",
            why_it_works=(
                f"observed outcome: 1of1 score moved {delta:+d} "
                "in the period after this change"
            ),
            source="progress",
        )
        for change in latest.changed
    ]
    _append(settings, entries)
    return len(entries)
