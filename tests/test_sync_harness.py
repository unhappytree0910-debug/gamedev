from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
BUNDLE = Path(".agents/skills")
LOCK = Path(".harness-lock.json")


def deploy(target, engine, *, check=False, source=ROOT):
    command = [
        sys.executable,
        str(source / "scripts/sync_harness.py"),
        "--engine",
        engine,
        "--target",
        str(target),
    ]
    if check:
        command.append("--check")
    return subprocess.run(command, cwd=target.parent, capture_output=True, text=True)


def succeed(result):
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    ("engine", "foreign_prefix", "heading", "other_heading"),
    [
        ("godot4", "phaser4-", "## Godot 4", "## Phaser 4"),
        ("phaser4", "godot", "## Phaser 4", "## Godot 4"),
    ],
)
def test_engine_bundle_and_lock(tmp_path, engine, foreign_prefix, heading, other_heading):
    target = tmp_path / "new project"
    succeed(deploy(target, engine))
    succeed(deploy(target, engine, check=True))
    expected = {
        skill.name
        for category in ("common", engine, "pipeline")
        for skill in (ROOT / "core/skills" / category).iterdir()
    }
    assert {skill.name for skill in (target / BUNDLE).iterdir()} == expected
    assert not any(skill.startswith(foreign_prefix) for skill in expected)
    guide = (target / "AGENTS.md").read_text()
    assert heading in guide
    assert other_heading not in guide
    assert "<!-- engine:" not in guide

    lock_before = (target / LOCK).read_bytes()
    distributed = [target / "AGENTS.md", *(target / BUNDLE).rglob("*")]
    hashes = {
        path.relative_to(target).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in distributed if path.is_file()
    }
    assert json.loads(lock_before) == {"engine": engine, "files": hashes}
    succeed(deploy(target, engine))
    assert (target / LOCK).read_bytes() == lock_before


@pytest.mark.parametrize("drift", ["edited", "missing", "guide", "lock", "foreign", "same-engine"])
def test_check_rejects_drift_and_sync_repairs_it(tmp_path, drift):
    target = tmp_path / "game"
    succeed(deploy(target, "godot4"))
    skill = target / BUNDLE / "game-ui-composition/SKILL.md"
    original_lock = (target / LOCK).read_bytes()

    if drift in {"foreign", "same-engine"}:
        path = target / BUNDLE / ("phaser4-scenes" if drift == "foreign" else "godot-unused")
        path.mkdir()
    elif drift == "missing":
        skill.unlink()
    else:
        path = {"edited": skill, "guide": target / "AGENTS.md", "lock": target / LOCK}[drift]
        path.write_text("modified")

    assert deploy(target, "godot4", check=True).returncode == 1
    if drift == "missing":
        assert not skill.exists()
    elif drift in {"foreign", "same-engine"}:
        assert path.is_dir()
    else:
        assert path.read_text() == "modified"
    succeed(deploy(target, "godot4"))
    assert (target / LOCK).read_bytes() == original_lock
    succeed(deploy(target, "godot4", check=True))


def test_engine_switch_keeps_project_files(tmp_path):
    target = tmp_path / "game"
    succeed(deploy(target, "godot4"))
    unrelated = target / ".agents/settings.json"
    unrelated.write_text("{}")
    assert deploy(target, "phaser4", check=True).returncode == 1
    succeed(deploy(target, "phaser4"))
    assert unrelated.read_text() == "{}"
    assert not list((target / BUNDLE).glob("godot*"))
    assert list((target / BUNDLE).glob("phaser4-*"))
    succeed(deploy(target, "phaser4", check=True))


def test_check_compares_current_source_and_detects_misclassified_skill(tmp_path):
    target = tmp_path / "game"
    source = tmp_path / "source"
    (source / "scripts").mkdir(parents=True)
    shutil.copy(ROOT / "scripts/sync_harness.py", source / "scripts")
    shutil.copytree(ROOT / "core", source / "core", ignore=shutil.ignore_patterns("starters"))
    succeed(deploy(target, "godot4", source=source))
    (source / "core/skills/common/game-ui-composition/VERSION").write_text("new version")
    assert deploy(target, "godot4", check=True, source=source).returncode == 1

    (source / "core/skills/common/phaser4-leak").mkdir()
    result = deploy(target, "godot4", source=source)
    assert result.returncode == 1
    assert "wrong category" in result.stderr
    assert not (target / BUNDLE / "phaser4-leak").exists()


def test_symlinks_cannot_redirect_writes(tmp_path):
    target = tmp_path / "game"
    succeed(deploy(target, "godot4"))
    untouched = tmp_path / "untouched"
    untouched.write_text("external")
    skill = target / BUNDLE / "game-ui-composition/SKILL.md"
    skill.unlink()
    skill.symlink_to(untouched)

    assert deploy(target, "godot4", check=True).returncode == 1
    succeed(deploy(target, "godot4"))
    assert not skill.is_symlink()
    assert untouched.read_text() == "external"


def test_pixelbolt_resolves_checkout_independently_of_working_directory(tmp_path, monkeypatch):
    harness = tmp_path / "harness"
    (harness / "core").mkdir(parents=True)
    shutil.copy(ROOT / "core/AGENTS.template.md", harness / "core")
    vendor = harness / "vendor/pixelbolt-pixel-art"
    (vendor / "scripts").mkdir(parents=True)
    query = vendor / "scripts/pb_query.py"
    query.write_text(
        "from pathlib import Path\nimport sys\n"
        "print(Path.cwd())\nprint(sys.argv[1])\n",
        encoding="utf-8",
    )

    skill = Path("pixelbolt-pixel-art/scripts/pb_query.py")
    deployed = harness / "game/.agents/skills" / skill
    deployed.parent.mkdir(parents=True)
    shutil.copy(ROOT / "core/skills/pipeline" / skill, deployed)
    monkeypatch.delenv("GAMEDEV_ROOT", raising=False)
    monkeypatch.delenv("PIXELBOLT_ROOT", raising=False)

    def query_from(wrapper):
        result = subprocess.run(
            [sys.executable, str(wrapper), "tile palette"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
        )
        succeed(result)
        assert result.stdout.splitlines() == [str(vendor), "tile palette"]

    query_from(deployed)
    standalone = tmp_path / "standalone/pb_query.py"
    standalone.parent.mkdir()
    shutil.copy(deployed, standalone)
    monkeypatch.setenv("GAMEDEV_ROOT", str(harness))
    query_from(standalone)
    monkeypatch.setenv("PIXELBOLT_ROOT", str(vendor))
    monkeypatch.setenv("GAMEDEV_ROOT", str(tmp_path / "invalid"))
    query_from(standalone)



def test_concurrent_syncs_leave_a_complete_bundle(tmp_path):
    target = tmp_path / "game"
    with ThreadPoolExecutor(max_workers=2) as pool:
        godot = pool.submit(deploy, target, "godot4")
        phaser = pool.submit(deploy, target, "phaser4")
        succeed(godot.result())
        succeed(phaser.result())

    engine = json.loads((target / LOCK).read_text())["engine"]
    succeed(deploy(target, engine, check=True))


def test_sync_seeds_default_and_preserves_project_art_contract(tmp_path):
    target = tmp_path / "game"
    contract = target / "design/art.contract.json"
    succeed(deploy(target, "godot4"))
    assert contract.read_bytes() == (ROOT / "core/contracts/default-pixel-2d.contract.json").read_bytes()

    custom = json.loads(contract.read_bytes())
    custom["ppu"] *= 2
    contract.write_text(json.dumps(custom))
    succeed(deploy(target, "phaser4"))
    succeed(deploy(target, "phaser4", check=True))
    assert json.loads(contract.read_bytes()) == custom
