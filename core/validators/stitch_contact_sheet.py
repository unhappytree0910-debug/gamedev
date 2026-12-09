#!/usr/bin/env python3
"""Build a stamped contact sheet from up to nine viewport captures."""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GRID_SIZE = 3
PADDING = 6
CELL_BACKGROUND = (16, 20, 27)


def load_frames(frames_dir: Path, meta_path: Path) -> list[tuple[Image.Image, str]]:
    metadata = json.loads(meta_path.read_text(encoding="utf-8"))
    if not isinstance(metadata, list) or not 1 <= len(metadata) <= GRID_SIZE**2:
        raise ValueError("Frame metadata must contain one to nine captures.")

    frames = []
    for entry in metadata:
        if not isinstance(entry, dict):
            raise ValueError("Each frame metadata entry must be an object.")
        filename = entry["file"]
        if not isinstance(filename, str) or Path(filename).name != filename:
            raise ValueError("Each frame file must be a filename inside --frames-dir.")
        inputs = entry["active_inputs"]
        if not isinstance(inputs, list) or not all(isinstance(value, str) for value in inputs):
            raise ValueError("active_inputs must be an array of action names.")

        with Image.open(frames_dir / filename) as image:
            if image.mode == "RGB":
                frame = image.copy()
            else:
                rgba = image.convert("RGBA")
                background = Image.new("RGBA", rgba.size, (*CELL_BACKGROUND, 255))
                frame = Image.alpha_composite(background, rgba).convert("RGB")
        badge = f"[#{entry['index']} | F:{entry['frame']} | {entry['label']} | IN:{','.join(inputs)}]"
        frames.append((frame, badge))
    return frames


def stitch(frames_dir: Path, meta_path: Path, output: Path, allow_solid: bool = False) -> None:
    frames = load_frames(frames_dir, meta_path)
    first_color = frames[0][0].getpixel((0, 0))
    # Every RGB channel has zero variance exactly when its extrema match
    # the same reference pixel in every frame.
    if not allow_solid and all(
        frame.getextrema() == tuple((channel, channel) for channel in first_color)
        for frame, _ in frames
    ):
        raise ValueError("Captured pixels have zero variance (solid color). Use --allow-solid to override.")

    font = ImageFont.load_default()
    badge_boxes = [font.getbbox(badge) for _, badge in frames]
    bar_height = max(bottom - top for _, top, _, bottom in badge_boxes) + PADDING * 2
    cell_width = max(
        max(frame.width for frame, _ in frames),
        max(right - left for left, _, right, _ in badge_boxes) + PADDING * 2,
    )
    cell_height = max(bar_height, max(frame.height for frame, _ in frames))
    sheet = Image.new("RGB", (cell_width * GRID_SIZE, cell_height * GRID_SIZE), CELL_BACKGROUND)
    draw = ImageDraw.Draw(sheet, "RGBA")

    for cell, ((frame, badge), (left, top, _, _)) in enumerate(zip(frames, badge_boxes)):
        x = (cell % GRID_SIZE) * cell_width
        y = (cell // GRID_SIZE) * cell_height
        resized = ImageOps.contain(frame, (cell_width, cell_height), Image.Resampling.NEAREST)
        sheet.paste(resized, (x + (cell_width - resized.width) // 2, y + (cell_height - resized.height) // 2))
        draw.rectangle((x, y, x + cell_width - 1, y + bar_height - 1), fill=(0, 0, 0, 176))
        draw.text((x + PADDING - left, y + PADDING - top), badge, font=font, fill=(255, 255, 255))

    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, format="PNG")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames-dir", required=True, type=Path)
    parser.add_argument("--meta", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--allow-solid", action="store_true")
    args = parser.parse_args()
    try:
        stitch(args.frames_dir, args.meta, args.out, args.allow_solid)
    except (KeyError, OSError, ValueError) as exc:
        print(f"stitch_contact_sheet: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
