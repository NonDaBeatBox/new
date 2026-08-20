"""The Founder Study: research, the library, and how lessons reach clients."""

from pathlib import Path
from types import SimpleNamespace

from oneofone import founders, prompts
from oneofone.config import Settings
from oneofone.llm import EngineLLM
from oneofone.pipeline import Engine
from oneofone.schemas import AudienceLock, Category


def test_research_fills_the_library_and_stamps_dates(settings):
    engine = Engine(settings)
    research = engine.founder_research(count=3)
    added, skipped = founders.record(settings, research)
    assert added and not skipped
    stored = founders.load(settings)
    assert {p.name for p in stored} == set(added)
    assert all(p.studied_on is not None for p in stored)
    assert all(p.lesson_in_one_line for p in stored)
    assert all(s.for_a_local_shop for p in stored for s in p.skills)


def test_research_never_duplicates_a_founder(settings):
    engine = Engine(settings)
    founders.record(settings, engine.founder_research())
    before = len(founders.load(settings))
    added, skipped = founders.record(settings, engine.founder_research())
    assert added == []
    assert skipped  # mock returns the same batch — all recognized and skipped
    assert len(founders.load(settings)) == before


def test_studied_names_reach_the_research_prompt(settings):
    engine = Engine(settings)
    founders.record(settings, engine.founder_research())
    prompt = prompts.founder_research(founders.studied_names(settings), count=3)
    assert "do not repeat" in prompt
    assert "Sara Blakely" in prompt


def test_lessons_prefer_matching_category(settings):
    founders.record(settings, Engine(settings).founder_research())
    lessons = founders.lessons_for(settings, category=Category.RESTAURANT, limit=2)
    # Tan is tagged for restaurants; Blakely is not — matched profile leads.
    assert lessons.startswith("- [Tan Passakornnatee")
    assert len(lessons.splitlines()) == 2


def test_lessons_flow_into_signature_and_compass(settings, audit_intake, compass_intake):
    founders.record(settings, Engine(settings).founder_research())
    engine = Engine(settings)

    captured = {}
    original = engine.llm.structured

    def spy(*, stage, system, prompt, output_model, effort=None):
        captured[stage] = prompt
        return original(
            stage=stage, system=system, prompt=prompt,
            output_model=output_model, effort=effort,
        )

    engine.llm.structured = spy
    engine.run_audit(audit_intake)
    engine.run_compass(compass_intake)
    assert "FROM FOUNDERS WHO'VE DONE IT" in captured["signature_engine"]
    assert "FROM FOUNDERS WHO'VE DONE IT" in captured["compass"]
    # And an empty library injects nothing.
    empty = prompts.compass(
        compass_intake,
        AudienceLock(
            audience="a", profile="p", desires=["d"], platforms=["x"],
            evidence="e", youth_audience=False, confidence="high",
        ),
        Engine(settings).twin_study(compass_intake, _lock()),
        playbook_notes="",
        founder_notes="",
    )
    assert "FROM FOUNDERS" not in empty


def _lock() -> AudienceLock:
    return AudienceLock(
        audience="office workers", profile="p", desires=["d"], platforms=["x"],
        evidence="e", youth_audience=False, confidence="high",
    )


def test_founders_cli_research_and_list(tmp_path, capsys):
    from oneofone.cli import main

    main(["founders", "research", "--mock", "--home", str(tmp_path)])
    out = capsys.readouterr().out
    assert "+ Sara Blakely" in out
    assert "library now holds 2" in out

    main(["founders", "list", "--home", str(tmp_path), "--category", "restaurant"])
    out = capsys.readouterr().out
    assert "Tan Passakornnatee" in out
    assert "Sara Blakely" not in out


def test_founders_research_print_flag(tmp_path, capsys):
    from oneofone.cli import main

    main(["founders", "research", "--mock", "--home", str(tmp_path), "--print"])
    out = capsys.readouterr().out
    assert "Rejection as a daily metric" in out  # full profile rendered


def test_founders_list_distinguishes_no_match_from_empty(tmp_path, capsys):
    import pytest as _pytest

    from oneofone.cli import main

    main(["founders", "research", "--mock", "--home", str(tmp_path)])
    capsys.readouterr()
    main(["founders", "list", "--home", str(tmp_path), "--category", "barbershop"])
    out = capsys.readouterr().out
    assert "No founders tagged 'barbershop'" in out
    assert "2 in the library" in out
    with _pytest.raises(SystemExit):
        main(["founders", "list", "--home", str(tmp_path), "--category", "pizza"])


def test_cron_commit_gate_sees_untracked_library():
    # The workflow must stage before gating: `git diff --quiet` alone is
    # blind to the untracked founders.jsonl a first run creates.
    text = (
        Path(__file__).resolve().parent.parent
        / ".github"
        / "workflows"
        / "founder-research.yml"
    ).read_text(encoding="utf-8")
    add_pos = text.index("git add founders/")
    gate_pos = text.index("git diff --cached --quiet")
    assert add_pos < gate_pos
    assert "git diff --quiet -- founders/" not in text


# -- model routing ----------------------------------------------------------

class _RecordingClient:
    def __init__(self, result):
        outer = self

        class _Messages:
            def parse(self, **kwargs):
                outer.calls.append(("plain", kwargs))
                return result

        class _BetaMessages:
            def parse(self, **kwargs):
                outer.calls.append(("beta", kwargs))
                return result

        self.calls = []
        self.messages = _Messages()
        self.beta = SimpleNamespace(messages=_BetaMessages())


def _fake_response():
    return SimpleNamespace(
        stop_reason="end_turn",
        stop_details=None,
        parsed_output=_lock(),
    )


def _structured(model: str, fallbacks: bool = True, effort=None):
    llm = EngineLLM(Settings(mock=False, model=model, fallbacks=fallbacks))
    client = _RecordingClient(_fake_response())
    llm._client = client
    llm.structured(
        stage="audience_lock", system="s", prompt="p",
        output_model=AudienceLock, effort=effort,
    )
    return client.calls[0]


def test_top_tier_models_get_server_side_fallbacks():
    surface, kwargs = _structured("claude-fable-5")
    assert surface == "beta"
    assert kwargs["fallbacks"] == "default"
    assert kwargs["betas"] == ["server-side-fallback-2026-07-01"]


def test_other_models_use_the_plain_surface():
    surface, kwargs = _structured("claude-sonnet-5")
    assert surface == "plain"
    assert "fallbacks" not in kwargs


def test_fallbacks_can_be_disabled():
    surface, _ = _structured("claude-fable-5", fallbacks=False)
    assert surface == "plain"


def test_effort_is_passed_through_output_config():
    _, kwargs = _structured("claude-fable-5", effort="xhigh")
    assert kwargs["output_config"] == {"effort": "xhigh"}
