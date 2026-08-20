"""CLI smoke tests, all in mock mode."""

from pathlib import Path

from oneofone.cli import main

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def _run(args, tmp_path, capsys):
    main(args + ["--mock", "--home", str(tmp_path)])
    return capsys.readouterr()


def test_new_writes_a_fillable_template(tmp_path, capsys):
    target = tmp_path / "intake.yaml"
    main(["new", str(target)])
    text = target.read_text(encoding="utf-8")
    assert "public_data:" in text
    assert "audience_hint:" in text


def test_teaser_command(tmp_path, capsys):
    out = _run(["teaser", str(EXAMPLES / "bangkok-cafe.yaml")], tmp_path, capsys)
    assert "1of1 Score" in out.out
    assert (tmp_path / "clients" / "baan-kafae-ari" / "report.md").exists()


def test_audit_command_with_print(tmp_path, capsys):
    out = _run(
        ["audit", str(EXAMPLES / "us-barbershop.yaml"), "--print"], tmp_path, capsys
    )
    assert "Signature Moves" in out.out
    assert (tmp_path / "clients" / "fade-theory-silver-spring" / "progress.md").exists()


def test_compass_command(tmp_path, capsys):
    out = _run(["compass", str(EXAMPLES / "compass-congee.yaml")], tmp_path, capsys)
    assert (tmp_path / "clients" / "morning-pot" / "compass.md").exists()


def test_progress_command(tmp_path, capsys):
    _run(["teaser", str(EXAMPLES / "bangkok-cafe.yaml")], tmp_path, capsys)
    main(["progress", "baan-kafae-ari", "--home", str(tmp_path)])
    out = capsys.readouterr()
    assert "Baan Kafae" in out.out


def test_playbook_command_after_audit(tmp_path, capsys):
    _run(["audit", str(EXAMPLES / "bangkok-cafe.yaml")], tmp_path, capsys)
    main(["playbook", "--home", str(tmp_path)])
    out = capsys.readouterr()
    assert "playbook entries" in out.out


def test_street_command(tmp_path, capsys):
    out_file = tmp_path / "street-index.md"
    _run(
        [
            "street",
            "Test Street",
            str(EXAMPLES / "bangkok-cafe.yaml"),
            str(EXAMPLES / "us-barbershop.yaml"),
            "--out",
            str(out_file),
        ],
        tmp_path,
        capsys,
    )
    index = out_file.read_text(encoding="utf-8")
    assert "Baan Kafae" in index
    assert "Fade Theory" in index
