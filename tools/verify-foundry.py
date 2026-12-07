#!/usr/bin/env python3
"""Exercise the production asset CLI using synthetic, reproducible art."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
PROCESSOR = ROOT / ".agents/skills/pixel-asset-foundry/scripts/process_and_validate.py"
MAGENTA = (255, 0, 255)
COLORS = {MAGENTA, (21, 21, 21), (117, 142, 210), (255, 165, 87)}
CANONICAL = "assets/raw/probe/canonical-base.png"
MANIFEST = "assets/raw/probe/actions.json"


def fixture(root):
    raw = root / "assets/raw/probe"
    raw.mkdir(parents=True)
    (root / "assets/raw/.gdignore").touch()
    (root / "phaser4").mkdir()
    (root / "phaser4/package.json").write_text("{}\n")
    sheet = Image.new("RGB", (310, 145), MAGENTA)
    draw = ImageDraw.Draw(sheet)
    for x, top, width, bottom in ((12, 10, 80, 120), (174, 20, 99, 124)):
        draw.rectangle((x, top, x + width, bottom), fill="#151515")
        draw.rectangle((x + 8, top + 8, x + width - 8, bottom - 8), fill="#758ed2")
        draw.rectangle((x + 16, top + 30, x + 30, top + 49), fill=MAGENTA)
        draw.rectangle((x + 35, top + 14, x + 56, top + 45), fill="#ffa557")
    sheet.save(raw / "actions.png")
    sheet.crop((0, 0, 150, 140)).save(root / CANONICAL)
    manifest = {"animations": [{
        "name": "walk_right", "image": "assets/raw/probe/actions.png",
        "frames": 2, "fps": 8, "loop": True,
    }]}
    (root / MANIFEST).write_text(json.dumps(manifest))

    checker = Image.new("RGB", (80, 80))
    checker_draw = ImageDraw.Draw(checker)
    for y in range(0, 80, 8):
        for x in range(0, 80, 8):
            checker_draw.rectangle((x, y, x + 7, y + 7),
                                   fill="#b1b1b1" if (x // 8 + y // 8) % 2 else "#d7d7d7")
    checker.save(raw / "checker.png")


def invoke(root, output, name, *options, expected=0):
    result = subprocess.run(
        [sys.executable, str(PROCESSOR), "--root", str(root), "--entity-id", name,
         "--canonical", CANONICAL, *options],
        capture_output=True, text=True, timeout=30, check=False,
    )
    (output / f"{name}.log").write_text(result.stdout + result.stderr)
    folder = root / "assets/generated" / name
    if folder.is_dir():
        shutil.copytree(folder, output / name, dirs_exist_ok=True)
    assert result.returncode == expected, f"{name}: {result.stdout}{result.stderr}"
    return folder


def check_atlas(folder, size, expected_counts):
    name = folder.name
    qa = json.loads((folder / f"{name}_qa_report.json").read_text())
    assert qa["passed"] and qa["cell"] == [size, size] and qa["palette_colors"] == len(COLORS), qa
    assert {clip: entry["frames"] for clip, entry in qa["animations"].items()} == expected_counts, qa
    frame_data = json.loads((folder / f"{name}_phaser4.json").read_text())
    frames = frame_data["frames"]
    assert len(frames) == sum(expected_counts.values())
    atlas_file = folder / f"{name}_atlas.png"
    with Image.open(atlas_file) as source:
        atlas = source.convert("RGBA")
    assert frame_data["meta"]["size"] == {"w": atlas.width, "h": atlas.height}
    assert set(atlas.getchannel("A").get_flattened_data()) == {0, 255}
    assert {pixel[:3] for pixel in atlas.get_flattened_data() if pixel[3]} <= COLORS

    crops = {}
    for key, frame in frames.items():
        rect = frame["frame"]
        x, y = rect["x"], rect["y"]
        assert rect["w"] == rect["h"] == size and 0 <= x <= atlas.width - size and 0 <= y <= atlas.height - size
        crop = atlas.crop((x, y, x + size, y + size))
        assert crop.getbbox() and abs(crop.getbbox()[3] - 1 - qa["foot_baseline_y"]) < 2, key
        crops[key] = crop
    if "walk_left" in expected_counts:
        for index in range(expected_counts["walk_left"]):
            flipped = crops[f"walk_right/{index:03d}"].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            assert flipped.tobytes() == crops[f"walk_left/{index:03d}"].tobytes()
        assert (*MAGENTA, 255) in atlas.get_flattened_data(), "Interior magenta was removed"

    tres = (folder / f"{name}_frames.tres").read_text()
    assert f'res://assets/generated/{name}/{name}_atlas.png' in tres
    assert tres.count('[sub_resource type="AtlasTexture"') == len(frames)
    return {"backend": qa["backend"], "frames": len(frames),
            "atlas_sha256": sha256(atlas_file.read_bytes()).hexdigest()}


def check_rejection(folder, text):
    qa = json.loads((folder / f"{folder.name}_qa_report.json").read_text())
    assert not qa["passed"] and text in " ".join(qa["errors"]), qa
    assert not (folder / f"{folder.name}_atlas.png").exists(), "Failed QA published an atlas"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "evidence/generated/quality/foundry")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"passed": False, "checks": {}}
    try:
        with TemporaryDirectory(prefix="foundry-quality-") as temporary:
            root = Path(temporary)
            fixture(root)
            options_a = ("--track", "A", "--size", "64x64", "--manifest", MANIFEST,
                         "--mirror", "--targets", "godot", "phaser4")
            track_a = invoke(root, args.output, "track-a", *options_a)
            check_a = check_atlas(track_a, 64, {"walk_right": 2, "walk_left": 2})
            for name in ("track-a_atlas.png", "track-a_phaser4.json"):
                public = root / "phaser4/public/assets/generated/track-a" / name
                assert public.read_bytes() == (track_a / name).read_bytes()
            assert check_a == check_atlas(invoke(root, args.output, "track-a", *options_a),
                                         64, {"walk_right": 2, "walk_left": 2})
            report["checks"]["track_a"] = check_a

            track_b = invoke(root, args.output, "track-b", "--track", "B", "--size", "24x24",
                             "--single-image", CANONICAL)
            report["checks"]["track_b"] = check_atlas(track_b, 24, {"default": 1})

            folder = invoke(root, args.output, "invalid-checker", "--track", "A", "--size", "64x64",
                            "--single-image", "assets/raw/probe/checker.png", expected=1)
            check_rejection(folder, "fake checkerboard")
            report["checks"]["reject_checkerboard"] = True

            folder = invoke(root, args.output, "invalid-palette", "--track", "B", "--size", "24x24",
                            "--single-image", CANONICAL, "--palette-limit", "2", expected=1)
            check_rejection(folder, "Canonical palette has")
            report["checks"]["reject_palette_overflow"] = True
            report["passed"] = True
    except Exception as error:
        report["error"] = str(error)
        raise
    finally:
        (args.output / "quality.json").write_text(json.dumps(report, indent=2) + "\n")
    print("Foundry quality: PASS (tracks A/B, deterministic atlas, mirroring, engine files and QA failures)")


if __name__ == "__main__":
    main()
