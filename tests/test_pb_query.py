import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = Path(".agents/skills/pixelbolt-pixel-art/scripts/pb_query.py")
DOMAINS = "base autotile bodies crystal fluid fx normals poses powder scene stack wave".split()


def query(*args, root=ROOT, cwd=None):
    return subprocess.run(
        [sys.executable, str(root / SCRIPT_PATH), *args],
        cwd=cwd,
        capture_output=True,
        check=False,
    )


@pytest.fixture
def isolated_bundle(tmp_path):
    script = tmp_path / SCRIPT_PATH
    script.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / SCRIPT_PATH, script)
    vendor = tmp_path / "vendor/pixelbolt-pixel-art"
    (vendor / "docs").mkdir(parents=True)
    return tmp_path, vendor


def test_domain_index_lists_all_domains_with_top_level_keys():
    result = query("--domains")
    assert result.returncode == 0, result.stderr
    assert len(result.stdout) <= 1024
    entries = dict(line.split(": ", 1) for line in result.stdout.decode().splitlines())
    assert list(entries) == DOMAINS
    assert "width" in entries["fluid"]
    assert "recipe" in entries["normals"]


@pytest.mark.parametrize("domain", DOMAINS)
def test_domain_slices_are_valid_json_and_fit_byte_budget(domain):
    result = query("--domain", domain)
    assert result.returncode == 0, result.stderr
    assert len(result.stdout) <= 4096
    assert "properties" in json.loads(result.stdout)


def test_local_defs_are_inlined_and_dot_path_can_follow_array_items(tmp_path):
    result = query("--domain", "fluid", "--key", "symbols.additionalProperties", cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    rows = json.loads(result.stdout)
    assert "$ref" not in rows
    assert rows["type"] == "array"
    assert rows["items"]["type"] == "string"

    frame_duration = query("--domain", "base", "--key", "frames.duration")
    assert frame_duration.returncode == 0, frame_duration.stderr
    assert json.loads(frame_duration.stdout)["type"] == "integer"


def test_legacy_definitions_inline_with_pointer_escaping_and_cycle_limit(isolated_bundle):
    root, vendor = isolated_bundle
    schema = {
        "properties": {
            "node": {"$ref": "#/definitions/item~1list"},
            "choices": {"oneOf": [{"$ref": "#/definitions/item~1list"}, {"type": "null"}]},
        },
        "definitions": {
            "item/list": {
                "type": "object",
                "properties": {"next": {"$ref": "#/definitions/item~1list"}},
            },
        },
    }
    (vendor / "schema.json").write_text(json.dumps(schema), encoding="utf-8")
    result = query("--domain", "base", "--key", "node", root=root)
    assert result.returncode == 0, result.stderr
    node = json.loads(result.stdout)
    assert node["type"] == "object"
    assert node["properties"]["next"] == {"$ref": "#/definitions/item~1list"}

    result = query("--domain", "base", "--key", "choices.oneOf", root=root)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)[0]["type"] == "object"


def test_large_enum_is_summarized_and_supports_narrower_lookup(isolated_bundle):
    root, vendor = isolated_bundle
    values = [f"물결-{index:03}" for index in range(900)]
    schema = {"properties": {"kind": {"type": "string", "enum": values}}}
    (vendor / "schema.json").write_text(json.dumps(schema), encoding="utf-8")

    result = query("--domain", "base", "--key", "kind", root=root)
    assert result.returncode == 0, result.stderr
    assert len(result.stdout) <= 4096
    summary = json.loads(result.stdout)
    assert summary["enum"] == values[:4]
    assert summary["_enum_count"] == len(values)
    assert "--key" in summary["_query"]
    assert "kind.enum" in summary["_query"]

    item = query("--domain", "base", "--key", "kind.enum.899", root=root)
    assert item.returncode == 0, item.stderr
    assert json.loads(item.stdout) == values[-1]


def test_max_depth_controls_expansion():
    shallow = query("--domain", "fluid", "--key", "symbols", "--max-depth", "0")
    deeper = query("--domain", "fluid", "--key", "symbols", "--max-depth", "2")
    assert shallow.returncode == deeper.returncode == 0
    assert json.loads(shallow.stdout)["additionalProperties"] == {}
    assert json.loads(deeper.stdout)["additionalProperties"]["items"]["type"] == "string"


def test_unknown_key_is_an_error_without_partial_stdout():
    result = query("--domain", "fluid", "--key", "effects.noSuchKey")
    assert result.returncode != 0
    assert not result.stdout
    assert b"unknown schema key 'effects.noSuchKey'" in result.stderr
    assert b"Traceback" not in result.stderr


def test_headings_and_section_from_vendored_docs():
    headings = query("--doc-headings")
    assert headings.returncode == 0, headings.stderr
    assert len(headings.stdout) <= 4096
    assert b"agent-guide.md" in headings.stdout
    assert b"### Polygon parts and scale tracks" in headings.stdout
    assert b"wave-effects.md\n## Small example\n## Controls" in headings.stdout

    section = query("--doc-section", "wave-effects.md#controls")
    assert section.returncode == 0, section.stderr
    assert section.stdout.startswith(b"| Control | Effect |")
    assert b"`wavelength`" in section.stdout
    assert b"## Scope and review" not in section.stdout
    assert b"## Controls" not in section.stdout

    missing = query("--doc-section", "nonexistent-heading")
    assert missing.returncode != 0
    assert b"no document heading matches" in missing.stderr


def test_sections_skip_fenced_headings_and_truncate_utf8(isolated_bundle):
    root, vendor = isolated_bundle
    (vendor / "docs/topics.md").write_text(
        "# Guide\n## Effects\n```markdown\n### Pretend heading\n```\n"
        + "물" * 1600
        + "\n## Next\nUnrelated text.\n",
        encoding="utf-8",
    )

    headings = query("--doc-headings", "topics.md", root=root)
    assert headings.returncode == 0, headings.stderr
    assert b"Pretend heading" not in headings.stdout

    section = query("--doc-section", "Effects", root=root)
    assert section.returncode == 0, section.stderr
    assert len(section.stdout) <= 4096
    text = section.stdout.decode("utf-8")
    assert "### Pretend heading" in text
    assert "물물물" in text
    assert "Section shortened" in text
    assert "Unrelated text" not in text


def test_examples_filter_and_print_json_with_safe_paths():
    fluid = query("--examples", "--domain", "fluid")
    assert fluid.returncode == 0, fluid.stderr
    names = fluid.stdout.decode().splitlines()
    assert "drip.fluid.json" in names
    assert all(name.endswith(".fluid.json") for name in names)

    base = query("--examples", "--domain", "base")
    assert base.returncode == 0, base.stderr
    assert "fix-one-frame/blink-fix.json" in base.stdout.decode().splitlines()
    assert b"drip.fluid.json" not in base.stdout

    example = query("--example", "drip.fluid.json")
    assert example.returncode == 0, example.stderr
    assert json.loads(example.stdout)["format"] == "pixelforge-fluid"

    traversal = query("--example", "../schema.json")
    assert traversal.returncode != 0
    assert not traversal.stdout
