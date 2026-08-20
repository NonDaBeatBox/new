"""Regression tests for the defects found in the launch review.

Each test pins one confirmed finding so it can't quietly come back.
"""

from datetime import date
from pathlib import Path

import pytest
from pydantic import ValidationError

from oneofone import playbook, progress
from oneofone.cli import main
from oneofone.config import Settings
from oneofone.llm import EngineError, EngineLLM
from oneofone.pipeline import Engine
from oneofone.schemas import (
    AudienceLock,
    BusinessIntake,
    Category,
    Country,
    PlaybookEntry,
)


class _RaisingMessages:
    def __init__(self, exc: BaseException):
        self._exc = exc

    def parse(self, **_kwargs):
        raise self._exc


class _StubClient:
    def __init__(self, exc: BaseException):
        from types import SimpleNamespace

        self.messages = _RaisingMessages(exc)
        self.beta = SimpleNamespace(messages=_RaisingMessages(exc))


def _llm_with(exc: BaseException) -> EngineLLM:
    llm = EngineLLM(Settings(mock=False))
    llm._client = _StubClient(exc)
    return llm


def _call(llm: EngineLLM):
    return llm.structured(
        stage="audience_lock", system="s", prompt="p", output_model=AudienceLock
    )


def test_missing_api_key_becomes_friendly_error():
    # The SDK raises a bare TypeError (not AuthenticationError) when no
    # credentials resolve; the engine must not leak that traceback.
    exc = TypeError(
        "Could not resolve authentication method. Expected either api_key "
        "or auth_token to be set."
    )
    with pytest.raises(EngineError, match="--mock"):
        _call(_llm_with(exc))


def test_unrelated_typeerror_still_raises():
    with pytest.raises(TypeError, match="something else"):
        _call(_llm_with(TypeError("something else entirely")))


def test_schema_mismatch_becomes_friendly_error():
    # messages.parse raises pydantic.ValidationError on truncated/partial
    # output; that must surface as an EngineError, not a raw traceback.
    try:
        AudienceLock.model_validate({})
    except ValidationError as e:
        schema_error = e
    with pytest.raises(EngineError, match="Re-run"):
        _call(_llm_with(schema_error))


def test_derived_slug_collision_is_refused(settings, audit_intake):
    result = Engine(settings).run_teaser(audit_intake)
    other = audit_intake.model_copy(deep=True)
    other.slug = ""
    result.intake.slug = ""
    progress.record_audit(settings, result)

    other.city = "Silver Spring, MD"
    other.country = Country.US
    clash = Engine(settings).run_teaser(other)
    clash.intake.slug = ""
    with pytest.raises(EngineError, match="slug"):
        progress.record_audit(settings, clash)


def test_explicit_slug_bypasses_collision_check(settings, audit_intake):
    result = Engine(settings).run_teaser(audit_intake)
    progress.record_audit(settings, result)
    moved = audit_intake.model_copy(deep=True)
    moved.city = "Thonglor, Bangkok"  # same shop, new location, same slug
    moved_result = Engine(settings).run_teaser(moved)
    progress.record_audit(settings, moved_result)  # explicit slug: accepted
    assert len(progress.load_history(settings, "baan-kafae-ari")) == 2


def test_thai_tone_marks_produce_distinct_slugs():
    a = BusinessIntake(name="บ้านกาแฟ", city="Bangkok")
    b = BusinessIntake(name="บ่านกาแฟ", city="Bangkok")
    assert a.resolved_slug() != b.resolved_slug()
    assert "-" not in a.resolved_slug()


def test_teaser_never_overwrites_a_full_report(settings, audit_intake):
    engine = Engine(settings)
    progress.record_audit(settings, engine.run_audit(audit_intake))
    report = progress.client_dir(settings, "baan-kafae-ari") / "report.md"
    full_text = report.read_text(encoding="utf-8")
    assert "teaser" not in full_text.split("\n")[0].lower()

    progress.record_audit(settings, engine.run_teaser(audit_intake))
    assert report.read_text(encoding="utf-8") == full_text  # untouched
    # But a brand-new client's first teaser still writes report.md.
    assert len(progress.load_history(settings, "baan-kafae-ari")) == 2


def test_reaudit_outcomes_feed_the_playbook(settings, audit_intake):
    engine = Engine(settings)
    progress.record_audit(settings, engine.run_teaser(audit_intake))
    progress.record_audit(
        settings,
        engine.run_teaser(audit_intake),
        changed=["Hung the handwritten menu by the door"],
    )
    outcomes = [e for e in playbook.load(settings) if e.source == "progress"]
    assert len(outcomes) == 1
    assert outcomes[0].technique == "Hung the handwritten menu by the door"
    assert "score moved" in outcomes[0].why_it_works


def test_notes_for_matches_its_own_docstring_example(settings):
    entry = PlaybookEntry(
        day=date(2026, 8, 1),
        city="Singapore",
        country=Country.US,
        category=Category.RESTAURANT,
        audience="office lunch crowd",
        technique="posts the day's set at 10:45",
        kind="posting_rhythm",
        why_it_works="arrives inside the decision window",
        source="twin_study",
    )
    settings.playbook_path.parent.mkdir(parents=True, exist_ok=True)
    settings.playbook_path.write_text(entry.model_dump_json() + "\n", encoding="utf-8")
    notes = playbook.notes_for(
        settings, category=Category.CAFE, audience="Bangkok office workers"
    )
    assert "10:45" in notes


def test_notes_for_matches_thai_audiences():
    assert playbook._audience_overlap(
        "พนักงานออฟฟิศย่านอารีย์ช่วงพักเที่ยง", "กลุ่มพนักงานออฟฟิศวัยทำงาน"
    )
    assert not playbook._audience_overlap("วัยรุ่นสายสตรีท", "ครอบครัวมีลูกเล็ก")


EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def test_street_print_flag_prints_the_index(tmp_path, capsys):
    out_file = tmp_path / "index.md"
    main(
        [
            "street",
            "Test Street",
            str(EXAMPLES / "us-barbershop.yaml"),
            "--out",
            str(out_file),
            "--mock",
            "--home",
            str(tmp_path),
            "--print",
        ]
    )
    out = capsys.readouterr().out
    assert "The Street Index — Test Street" in out


def test_playbook_rejects_unknown_category(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["playbook", "--category", "pizza", "--home", str(tmp_path)])


def test_playbook_distinguishes_no_match_from_empty(tmp_path, capsys):
    main(["audit", str(EXAMPLES / "bangkok-cafe.yaml"), "--mock", "--home", str(tmp_path)])
    capsys.readouterr()
    main(["playbook", "--category", "boba", "--home", str(tmp_path)])
    out = capsys.readouterr().out
    assert "No entries for category 'boba'" in out
    assert "entries total" in out
