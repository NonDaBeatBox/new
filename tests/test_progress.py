"""The Progress File: the living file grows one honest row per audit."""

from oneofone import progress
from oneofone.pipeline import Engine


def test_record_audit_creates_the_client_folder(settings, audit_intake):
    result = Engine(settings).run_audit(audit_intake)
    directory = progress.record_audit(settings, result)
    assert (directory / "report.md").exists()
    assert (directory / "progress.md").exists()
    assert (directory / "history.json").exists()
    assert (directory / "intake.yaml").exists()
    assert directory.name == "baan-kafae-ari"


def test_reaudit_appends_history(settings, audit_intake):
    engine = Engine(settings)
    progress.record_audit(settings, engine.run_audit(audit_intake))
    progress.record_audit(
        settings,
        engine.run_audit(audit_intake),
        changed=["Replied to 10 Google reviews", "Started the 10:45 LINE post"],
    )
    history = progress.load_history(settings, "baan-kafae-ari")
    assert len(history) == 2
    assert history[-1].changed == [
        "Replied to 10 Google reviews",
        "Started the 10:45 LINE post",
    ]

    markdown = progress.progress_markdown(settings, "baan-kafae-ari")
    assert markdown.count("| 20") >= 2  # two dated score rows
    assert "Replied to 10 Google reviews" in markdown


def test_progress_for_unknown_client_fails_plainly(settings):
    try:
        progress.progress_markdown(settings, "no-such-shop")
        assert False, "should have raised"
    except FileNotFoundError as e:
        assert "no-such-shop" in str(e)


def test_next_moves_include_signature_first_steps(settings, audit_intake):
    result = Engine(settings).run_audit(audit_intake)
    progress.record_audit(settings, result)
    history = progress.load_history(settings, "baan-kafae-ari")
    joined = " ".join(history[-1].next_moves)
    for move in result.signature.moves:
        assert move.name in joined
