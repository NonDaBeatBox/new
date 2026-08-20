"""The whole engine, end to end, in mock mode — no API key, no network."""

from oneofone.pipeline import Engine
from oneofone import playbook


def test_teaser_runs_lock_and_report_only(settings, audit_intake):
    result = Engine(settings).run_teaser(audit_intake)
    assert result.is_teaser
    assert result.audience.audience
    assert "everyone" not in result.audience.audience.lower()
    assert 0 <= result.report_card.one_of_one_score <= 100
    assert 0 <= result.report_card.sameness_score <= 100
    assert result.lens_panel is None
    assert result.twin_study is None
    assert result.signature is None


def test_full_audit_produces_every_module(settings, audit_intake):
    result = Engine(settings).run_audit(audit_intake)
    assert not result.is_teaser
    assert len(result.lens_panel.reviews) >= 4
    assert result.twin_study.twins
    assert 2 <= len(result.signature.moves) <= 3
    # Every signature move answers the one question that matters.
    for move in result.signature.moves:
        assert move.desire_served.strip()
        assert move.only_them_because.strip()
        assert move.first_step.strip()


def test_full_audit_feeds_the_playbook(settings, audit_intake):
    assert playbook.load(settings) == []
    Engine(settings).run_audit(audit_intake)
    entries = playbook.load(settings)
    assert entries, "an audit must teach the playbook something"
    sources = {e.source for e in entries}
    assert "twin_study" in sources
    assert "signature" in sources
    # And a later similar shop gets those learnings injected.
    notes = playbook.notes_for(
        settings, category=audit_intake.category, audience="office workers lunch"
    )
    assert notes.strip()


def test_compass_produces_thirty_ordered_moves(settings, compass_intake):
    result = Engine(settings).run_compass(compass_intake)
    moves = result.compass.first_30_moves
    assert len(moves) == 30
    assert [m.order for m in moves] == list(range(1, 31))
    assert result.compass.positioning
    assert result.compass.watch_out
