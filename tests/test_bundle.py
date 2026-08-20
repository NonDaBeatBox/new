"""The one-file build: 1of1.py must stay current and actually work.

The committed bundle is generated from src/oneofone/ by tools/bundle.py;
these tests fail CI if someone edits the package without regenerating,
and prove the flat file runs the real pipeline.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUNDLE = ROOT / "1of1.py"
EXAMPLES = ROOT / "examples"


def _run(args, cwd):
    return subprocess.run(
        [sys.executable, str(BUNDLE), *args],
        cwd=cwd, capture_output=True, text=True, timeout=120,
    )


def test_committed_bundle_is_current(tmp_path):
    regenerated = tmp_path / "regenerated.py"
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "bundle.py"), "--out", str(regenerated)],
        capture_output=True, text=True, timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert regenerated.read_text(encoding="utf-8") == BUNDLE.read_text(
        encoding="utf-8"
    ), "1of1.py is stale — regenerate it with: python tools/bundle.py"


def test_bundle_runs_a_full_audit(tmp_path):
    result = _run(
        ["audit", str(EXAMPLES / "us-barbershop.yaml"), "--mock", "--home", "."],
        cwd=tmp_path,
    )
    assert result.returncode == 0, result.stderr
    assert "1of1 Score" in result.stdout
    report = tmp_path / "clients" / "fade-theory-silver-spring" / "report.md"
    assert "Signature Moves" in report.read_text(encoding="utf-8")


def test_bundle_keeps_playbook_and_founders_libraries_separate(tmp_path):
    # playbook.load and founders.load shadow each other in a flat namespace;
    # the module shims must keep each pointing at its own file.
    assert _run(
        ["audit", str(EXAMPLES / "bangkok-cafe.yaml"), "--mock", "--home", "."],
        cwd=tmp_path,
    ).returncode == 0
    assert _run(["founders", "research", "--mock", "--home", "."], cwd=tmp_path).returncode == 0

    playbook_out = _run(["playbook", "--home", "."], cwd=tmp_path)
    assert "playbook entries" in playbook_out.stdout
    assert "Sara Blakely" not in playbook_out.stdout

    founders_out = _run(["founders", "list", "--home", "."], cwd=tmp_path)
    assert "Sara Blakely" in founders_out.stdout
    assert (tmp_path / "playbook" / "playbook.jsonl").exists()
    assert (tmp_path / "founders" / "founders.jsonl").exists()


def test_bundle_compass_and_progress(tmp_path):
    assert _run(
        ["compass", str(EXAMPLES / "compass-congee.yaml"), "--mock", "--home", "."],
        cwd=tmp_path,
    ).returncode == 0
    assert (tmp_path / "clients" / "morning-pot" / "compass.md").exists()
