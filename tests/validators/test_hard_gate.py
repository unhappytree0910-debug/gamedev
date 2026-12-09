import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image
import pytest
import soundfile


ROOT = Path(__file__).resolve().parents[2]
VALIDATORS = ROOT / "core/validators"


def git(directory, *args):
    subprocess.run(["git", "-C", str(directory), *args], check=True, capture_output=True)


@pytest.fixture
def project(tmp_path):
    directory = tmp_path / "repo"
    game = directory / "nested game"
    game.mkdir(parents=True)
    git(directory, "init")
    git(directory, "-c", "user.name=Test", "-c", "user.email=test@example.org",
        "commit", "--allow-empty", "-m", "Baseline")
    return game


def run_gate(project, output, *args):
    result = subprocess.run(
        [sys.executable, str(VALIDATORS / "hard_gate.py"), "--project", str(project),
         "--output-dir", str(output), *args],
        check=False, capture_output=True, text=True,
    )
    assert (output / "hard_gate_report.json").exists(), result.stderr
    return result.returncode, json.loads((output / "hard_gate_report.json").read_text())


def test_gate_checks_valid_evidence_and_selected_assets(project):
    output = project / "capture"
    output.mkdir()
    sheet = Image.new("RGB", (90, 60), "black")
    sheet.putpixel((10, 10), (220, 220, 220))
    sheet.save(output / "contact_sheet.png")
    (output / "telemetry.json").write_text(json.dumps({
        "errors": [], "orphan_nodes": 0, "assertions": [{"passed": True}],
    }))
    art = project / "pixel.png"
    Image.new("RGB", (8, 8), "#181425").save(art)
    sound = project / "hit.wav"
    samples = 0.22 * np.cos(np.linspace(0, 10 * np.pi, 2400))
    soundfile.write(sound, samples, 48000)
    git(project, "add", "pixel.png")

    code, report = run_gate(project, output)
    assert code == 0
    assert report["passed"]
    assert set(report["checks"]["assets"]["files"]) == {"pixel.png", "hit.wav"}


def test_gate_aggregates_blank_evidence_and_asset_failures(project, tmp_path):
    output = tmp_path / "capture"
    output.mkdir()
    Image.new("RGB", (32, 32)).save(output / "frame.png")
    (output / "frames_meta.json").write_text(json.dumps([{
        "index": 0, "frame": 1, "label": "black", "active_inputs": [], "file": "frame.png",
    }]))
    subprocess.run(
        [sys.executable, str(VALIDATORS / "stitch_contact_sheet.py"), "--frames-dir", str(output),
         "--meta", str(output / "frames_meta.json"), "--out", str(output / "contact_sheet.png"),
         "--allow-solid"],
        check=True,
    )
    (output / "telemetry.json").write_text(json.dumps({
        "errors": ["renderer lost"], "orphan_nodes": 2, "assertions": [{"passed": 1}],
    }))
    Image.new("RGB", (8, 8), "#FF00FF").save(project / "bad.png")
    (project / "bad.wav").write_text("unreadable")

    code, report = run_gate(project, output)
    assert code == 1
    assert not report["passed"]
    assert not any(check["passed"] for check in report["checks"].values())
    assert len(report["checks"]["telemetry"]["errors"]) == 3
    assert set(report["checks"]["assets"]["files"]) == {"bad.png", "bad.wav"}


def test_nonexistent_revision_fails_asset_check(project, tmp_path):
    code, report = run_gate(project, tmp_path / "report", "--assets-only", "--base", "bad-ref")
    assert code == 1
    assert "enumerate changed assets" in report["checks"]["assets"]["errors"][0]


def test_gate_compares_committed_changes_and_skips_exact_moves(project, tmp_path):
    old_art = project.parent / "legacy.webp"
    Image.new("RGB", (8, 8), "#FF00FF").save(old_art)
    git(project.parent, "add", "legacy.webp")
    git(project, "-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "Asset")
    old_art.rename(project / old_art.name)
    Image.new("RGB", (8, 8), "#181425").save(project / "new.png")
    git(project.parent, "add", "-A")
    git(project, "-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "Move and add")

    code, report = run_gate(project, tmp_path / "report", "--assets-only", "--base", "HEAD^")
    assert code == 0
    assert set(report["checks"]["assets"]["files"]) == {"new.png"}
