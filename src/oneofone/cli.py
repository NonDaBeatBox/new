"""The 1of1 command line.

    1of1 new intake.yaml                 start a blank intake
    1of1 teaser intake.yaml              free report card (the marketing)
    1of1 audit intake.yaml               the full audit
    1of1 compass intake.yaml             the starting-from-zero door
    1of1 progress <slug>                 show a client's living file
    1of1 playbook [--category cafe]      what the engine has learned
    1of1 street "Ari, Bangkok" a.yaml b.yaml ...   the Street Index
    1of1 founders research               study a new batch of entrepreneurs
    1of1 founders list                   browse the founder library

Add --mock to any run to use canned outputs (no API key, no cost).
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import yaml
from pydantic import ValidationError

from . import founders, playbook, progress, render, schemas
from .config import Settings
from .llm import EngineError
from .pipeline import Engine

INTAKE_TEMPLATE = """\
# 1of1 intake — fill what you can see. Public data only; the owner's own
# words for story and quirks. Empty fields are fine; thin data just means
# a more careful report.

name: ""
slug: ""            # folder-safe id; derived from name if empty
door: audit         # audit (already running) | compass (starting from zero)
category: cafe      # cafe | boba | restaurant | barbershop | streetwear |
                    # family_restaurant | office_lunch | other
city: ""            # e.g. "Ari, Bangkok" or "Silver Spring, MD"
country: us         # us | th   (drives the price list shown)
language: en        # en | th   (report language)

audience_hint: ""   # owner's guess at who they serve; the engine verifies it
owner_story: ""     # why they started, in their own words
quirks: ""          # the cat, the grandma recipe, the 4am dough
idea: ""            # compass door only: the idea as the founder tells it

public_data:
  reviews: ""       # pasted review excerpts with star context
  socials: ""       # platforms, posting rhythm, formats, follower counts
  menu: ""          # menu / product list with prices
  pricing_notes: "" # their prices vs the street
  street: ""        # the neighborhood: who walks by, what neighbors do
"""


def _load_intake(path: str) -> schemas.BusinessIntake:
    file = Path(path)
    if not file.exists():
        sys.exit(f"No intake file at {path} — start one with: 1of1 new {path}")
    try:
        data = yaml.safe_load(file.read_text(encoding="utf-8"))
        return schemas.BusinessIntake.model_validate(data)
    except yaml.YAMLError as e:
        sys.exit(f"Could not read {path} as YAML: {e}")
    except ValidationError as e:
        problems = "; ".join(
            f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}" for err in e.errors()
        )
        sys.exit(f"Intake {path} is missing or misusing fields — {problems}")


def _settings(args: argparse.Namespace) -> Settings:
    settings = Settings()
    if getattr(args, "mock", False):
        settings.mock = True
    if getattr(args, "model", None):
        settings.model = args.model
    if getattr(args, "home", None):
        settings.home = Path(args.home)
    return settings


def _engine(settings: Settings) -> Engine:
    return Engine(settings, on_progress=lambda msg: print(msg, file=sys.stderr))


def _summary(result: schemas.AuditResult) -> str:
    card = result.report_card
    return (
        f"\n  {result.intake.name} — “{card.headline}”\n"
        f"  1of1 Score {card.one_of_one_score}/100 · "
        f"Sameness {card.sameness_score}/100 · "
        f"audience: {result.audience.audience}"
    )


# -- commands ---------------------------------------------------------------

def cmd_new(args: argparse.Namespace) -> None:
    path = Path(args.path)
    if path.exists() and not args.force:
        sys.exit(f"{path} already exists (use --force to overwrite).")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(INTAKE_TEMPLATE, encoding="utf-8")
    print(f"Blank intake written to {path}. Fill it in, then run:\n  1of1 teaser {path}")


def _run_audit(args: argparse.Namespace, teaser_only: bool) -> None:
    settings = _settings(args)
    intake = _load_intake(args.intake)
    engine = _engine(settings)
    result = engine.run_teaser(intake) if teaser_only else engine.run_audit(intake)
    changed = [c for c in (args.changed or []) if c.strip()]
    directory = progress.record_audit(settings, result, changed=changed)
    print(_summary(result))
    print(f"\n  Files in {directory}/ — report.md, progress.md, history.json")
    if args.print:
        markdown = render.teaser(result) if teaser_only else render.full_report(result)
        print("\n" + markdown)


def cmd_teaser(args: argparse.Namespace) -> None:
    _run_audit(args, teaser_only=True)


def cmd_audit(args: argparse.Namespace) -> None:
    _run_audit(args, teaser_only=False)


def cmd_compass(args: argparse.Namespace) -> None:
    settings = _settings(args)
    intake = _load_intake(args.intake)
    if intake.door != schemas.Door.COMPASS:
        print(
            "note: intake door is not 'compass' — running the compass anyway.",
            file=sys.stderr,
        )
    result = _engine(settings).run_compass(intake)
    directory = progress.claim_client_dir(settings, intake)
    out = directory / "compass.md"
    out.write_text(render.compass_report(result), encoding="utf-8")
    print(f"\n  {intake.name} — {result.compass.positioning}")
    print(f"\n  Compass written to {out}")
    if args.print:
        print("\n" + render.compass_report(result))


def cmd_progress(args: argparse.Namespace) -> None:
    settings = _settings(args)
    try:
        print(progress.progress_markdown(settings, args.slug))
    except FileNotFoundError as e:
        sys.exit(str(e))


def cmd_playbook(args: argparse.Namespace) -> None:
    settings = _settings(args)
    entries = playbook.load(settings)
    if args.category:
        valid = {c.value for c in schemas.Category}
        if args.category not in valid:
            sys.exit(
                f"Unknown category '{args.category}'. "
                f"One of: {', '.join(sorted(valid))}"
            )
        filtered = [e for e in entries if e.category.value == args.category]
        if entries and not filtered:
            print(
                f"No entries for category '{args.category}' yet "
                f"({len(entries)} entries total)."
            )
            return
        entries = filtered
    if not entries:
        print("Playbook is empty so far — it fills up as audits run.")
        return
    print(f"{len(entries)} playbook entries:\n")
    for e in entries:
        print(f"- [{e.day} · {e.city} · {e.category.value} · {e.audience}]")
        print(f"  {e.technique}")
        print(f"  why: {e.why_it_works}  (source: {e.source})")


def _print_profiles(profiles) -> None:
    for p in profiles:
        studied = f" · studied {p.studied_on}" if p.studied_on else ""
        print(f"- {p.name} — {p.known_for}{studied}")
        print(f"  {p.lesson_in_one_line}")
        for s in p.skills:
            print(f"    · {s.skill} ({s.kind}): {s.for_a_local_shop}")
        print()


def cmd_founders_research(args: argparse.Namespace) -> None:
    settings = _settings(args)
    research = _engine(settings).founder_research(count=args.count, focus=args.focus or "")
    added, skipped = founders.record(settings, research)
    for name in added:
        print(f"  + {name}")
    for name in skipped:
        print(f"  = {name} (already in the library, skipped)")
    total = len(founders.load(settings))
    print(f"\n  {len(added)} new founders studied · library now holds {total}.")
    print(f"  Library: {settings.founders_path}")
    if args.print and added:
        print()
        added_set = {name for name in added}
        _print_profiles([p for p in research.founders if p.name in added_set])


def cmd_founders_list(args: argparse.Namespace) -> None:
    settings = _settings(args)
    profiles = founders.load(settings)
    if not profiles:
        print(
            "No founders in the library yet — study a batch with: "
            "1of1 founders research"
        )
        return
    if args.category:
        valid = {c.value for c in schemas.Category}
        if args.category not in valid:
            sys.exit(
                f"Unknown category '{args.category}'. "
                f"One of: {', '.join(sorted(valid))}"
            )
        wanted = args.category.casefold()
        filtered = [
            p for p in profiles if any(wanted == r.casefold() for r in p.relevant_to)
        ]
        if not filtered:
            print(
                f"No founders tagged '{args.category}' yet "
                f"({len(profiles)} in the library)."
            )
            return
        profiles = filtered
    print(f"{len(profiles)} founders in the library:\n")
    _print_profiles(profiles)


def cmd_street(args: argparse.Namespace) -> None:
    settings = _settings(args)
    engine = _engine(settings)
    rows = []
    for intake_path in args.intakes:
        intake = _load_intake(intake_path)
        result = engine.run_teaser(intake)
        progress.record_audit(settings, result)
        rows.append((intake, result.report_card))
        print(_summary(result))
    language = rows[0][0].language.value if rows else "en"
    out = Path(args.out)
    markdown = render.street_index(args.street, rows, language)
    out.write_text(markdown, encoding="utf-8")
    print(f"\n  Street Index written to {out}")
    if args.print:
        print("\n" + markdown)


# -- parser -----------------------------------------------------------------

def _add_run_flags(p: argparse.ArgumentParser) -> None:
    p.add_argument("--mock", action="store_true", help="canned outputs, no API calls")
    p.add_argument("--model", help="override the Claude model id")
    p.add_argument("--home", help="where clients/ and playbook/ are written (default: .)")
    p.add_argument("--print", action="store_true", help="also print the full markdown")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="1of1",
        description="1of1 — the differentiation engine for small businesses.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_new = sub.add_parser("new", help="write a blank intake file")
    p_new.add_argument("path")
    p_new.add_argument("--force", action="store_true")
    p_new.set_defaults(fn=cmd_new)

    p_teaser = sub.add_parser("teaser", help="free report card (audience lock + report card)")
    p_teaser.add_argument("intake")
    p_teaser.add_argument("--changed", action="append", help="what the owner changed since last audit")
    _add_run_flags(p_teaser)
    p_teaser.set_defaults(fn=cmd_teaser)

    p_audit = sub.add_parser("audit", help="the full audit (all modules)")
    p_audit.add_argument("intake")
    p_audit.add_argument("--changed", action="append", help="what the owner changed since last audit")
    _add_run_flags(p_audit)
    p_audit.set_defaults(fn=cmd_audit)

    p_compass = sub.add_parser("compass", help="starting-from-zero: direction + first 30 moves")
    p_compass.add_argument("intake")
    _add_run_flags(p_compass)
    p_compass.set_defaults(fn=cmd_compass)

    p_progress = sub.add_parser("progress", help="show a client's living file")
    p_progress.add_argument("slug")
    p_progress.add_argument("--home", help="where clients/ live (default: .)")
    p_progress.set_defaults(fn=cmd_progress)

    p_playbook = sub.add_parser("playbook", help="what the engine has learned so far")
    p_playbook.add_argument("--category", help="filter: cafe, boba, restaurant, ...")
    p_playbook.add_argument("--home", help="where playbook/ lives (default: .)")
    p_playbook.set_defaults(fn=cmd_playbook)

    p_founders = sub.add_parser(
        "founders", help="the Founder Study: entrepreneur skills for client work"
    )
    founders_sub = p_founders.add_subparsers(dest="action", required=True)

    p_fr = founders_sub.add_parser(
        "research", help="study a new batch of successful entrepreneurs"
    )
    p_fr.add_argument("--count", type=int, default=3, help="founders per batch (default 3)")
    p_fr.add_argument("--focus", help="lean the batch toward a category, e.g. cafe")
    _add_run_flags(p_fr)
    p_fr.set_defaults(fn=cmd_founders_research)

    p_fl = founders_sub.add_parser("list", help="browse the founder library")
    p_fl.add_argument("--category", help="filter by relevant category, e.g. cafe")
    p_fl.add_argument("--home", help="where founders/ lives (default: .)")
    p_fl.set_defaults(fn=cmd_founders_list)

    p_street = sub.add_parser("street", help="teaser a whole street into a scoreboard")
    p_street.add_argument("street", help='street name, e.g. "Ari, Bangkok"')
    p_street.add_argument("intakes", nargs="+", help="intake files, one per shop")
    p_street.add_argument("--out", default="street-index.md")
    _add_run_flags(p_street)
    p_street.set_defaults(fn=cmd_street)

    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    try:
        args.fn(args)
    except EngineError as e:
        sys.exit(f"\n{e}")
    except BrokenPipeError:
        # Output piped into head/less and closed early — exit quietly.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(0)


if __name__ == "__main__":
    main()
