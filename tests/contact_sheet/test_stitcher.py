import json
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

STITCHER = Path(__file__).resolve().parents[2] / "core" / "validators" / "stitch_contact_sheet.py"


def run_stitcher(tmp_path, frames, *flags):
    metadata = []
    for index, frame in enumerate(frames):
        name = f"frame_{index:02d}.png"
        frame.save(tmp_path / name)
        metadata.append({
            "index": index, "frame": 15 + index, "label": "move_start",
            "active_inputs": ["ui_right"], "fps": 60.0, "file": name,
        })
    meta = tmp_path / "frames_meta.json"
    meta.write_text(json.dumps(metadata), encoding="utf-8")
    output = tmp_path / "contact_sheet.png"
    result = subprocess.run(
        [sys.executable, str(STITCHER), "--frames-dir", str(tmp_path), "--meta", str(meta),
         "--out", str(output), *flags],
        capture_output=True,
        text=True,
        check=False,
    )
    return result, output


def test_stamps_three_by_three_grid_with_nearest_neighbor(tmp_path):
    colors = [(30 + 20 * index, 115, 190) for index in range(9)]
    frames = [Image.new("RGB", (300, 120), color) for color in colors]
    frames[4] = Image.new("RGB", (150, 60), colors[4])
    ImageDraw.Draw(frames[4]).rectangle((75, 0, 149, 59), fill=(255, 0, 0))

    result, output = run_stitcher(tmp_path, frames)
    assert result.returncode == 0, result.stderr
    with Image.open(output) as sheet:
        assert sheet.size == (900, 360)
        for index, color in enumerate(colors):
            x, y = (index % 3) * 300, (index // 3) * 120
            assert sheet.getpixel((x + 20, y + 100)) == color
            bar_pixel = sheet.getpixel((x + 20, y))
            assert all(0 < shaded < original for shaded, original in zip(bar_pixel, color))
            badge_red, _, _ = sheet.crop((x, y, x + 300, y + 24)).getextrema()
            assert badge_red[1] > 200
        assert sheet.getpixel((449, 220)) == colors[4]
        assert sheet.getpixel((450, 220)) == (255, 0, 0)


@pytest.mark.parametrize("color", [(0, 0, 0), (72, 141, 210)])
def test_rejects_solid_capture_set(tmp_path, color):
    frame = Image.new("RGB", (300, 120), color)
    result, output = run_stitcher(tmp_path, [frame, frame])
    assert result.returncode == 1
    assert "zero variance" in result.stderr
    assert not output.exists()


def test_allow_solid_accepts_black_and_leaves_unused_cells_empty(tmp_path):
    frame = Image.new("RGB", (300, 120))
    result, output = run_stitcher(tmp_path, [frame], "--allow-solid")
    assert result.returncode == 0, result.stderr
    with Image.open(output) as sheet:
        assert sheet.size == (900, 360)
        assert sheet.getpixel((50, 100)) == (0, 0, 0)
        empty_cell = sheet.crop((300, 0, 600, 120)).getcolors()
        assert empty_cell == sheet.crop((600, 240, 900, 360)).getcolors()
        assert len(empty_cell) == 1


def test_accepts_solid_frames_if_capture_set_changes_color(tmp_path):
    frames = [Image.new("RGB", (300, 120), color) for color in ("black", "red")]
    result, output = run_stitcher(tmp_path, frames)
    assert result.returncode == 0, result.stderr
    assert output.is_file()


@pytest.mark.parametrize("count", [0, 10])
def test_rejects_capture_counts_outside_one_to_nine(tmp_path, count):
    frame = Image.new("RGB", (300, 120))
    result, output = run_stitcher(tmp_path, [frame] * count, "--allow-solid")
    assert result.returncode == 1
    assert "one to nine" in result.stderr
    assert not output.exists()
