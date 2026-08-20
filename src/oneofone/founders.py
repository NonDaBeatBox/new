"""The Founder Study library — skills of people who've already done it.

Every research run appends new entrepreneur profiles (public record only,
never gossip) to founders/founders.jsonl. Unlike clients/ and playbook/,
this file IS committed to the repo: founders are public figures, there's
no client data in it, and the every-couple-of-days research loop (see
.github/workflows/founder-research.yml) commits its findings here so both
sides of the team share one growing library.

Their skills feed client work through lessons_for(): the Signature Engine
and the Compass get a handful of matched founder lessons injected as
leads — translate, don't name-drop.
"""

from __future__ import annotations

from datetime import date
from typing import List, Tuple

from .config import Settings
from .schemas import Category, FounderProfile, FounderResearch


def _normalize(name: str) -> str:
    return " ".join(name.casefold().split())


def load(settings: Settings) -> List[FounderProfile]:
    path = settings.founders_path
    if not path.exists():
        return []
    profiles = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                profiles.append(FounderProfile.model_validate_json(line))
    return profiles


def studied_names(settings: Settings) -> List[str]:
    return [p.name for p in load(settings)]


def record(settings: Settings, research: FounderResearch) -> Tuple[List[str], List[str]]:
    """Append newly studied founders, skipping anyone already in the library.

    Returns (added_names, skipped_names).
    """
    known = {_normalize(n) for n in studied_names(settings)}
    added, skipped = [], []
    path = settings.founders_path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for profile in research.founders:
            if _normalize(profile.name) in known:
                skipped.append(profile.name)
                continue
            stored = profile.model_copy(deep=True)
            stored.studied_on = date.today()
            f.write(stored.model_dump_json() + "\n")
            known.add(_normalize(profile.name))
            added.append(profile.name)
    return added, skipped


def lessons_for(settings: Settings, *, category: Category, limit: int = 6) -> str:
    """Compact prompt-injectable founder lessons for this kind of shop.

    Category-matched profiles first, then the newest others, one line per
    skill, capped so prompts stay lean.
    """
    profiles = load(settings)
    if not profiles:
        return ""
    wanted = category.value.casefold()
    matched = [p for p in profiles if any(wanted == r.casefold() for r in p.relevant_to)]
    others = [p for p in profiles if p not in matched]
    lines: List[str] = []
    for profile in matched + list(reversed(others)):
        for skill in profile.skills:
            lines.append(
                f"- [{profile.name} — {profile.known_for}] {skill.skill}: "
                f"{skill.for_a_local_shop}"
            )
            if len(lines) >= limit:
                return "\n".join(lines)
    return "\n".join(lines)
