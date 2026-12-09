#!/usr/bin/env python3
"""Turn approved pixel intermediates into checked Godot and Phaser atlases."""

import argparse
from collections import deque
from io import BytesIO
import json
from importlib import import_module
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from foundry_paths import phaser_public, slug, within, write_atomic


def arguments():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=Path.cwd())
    cli.add_argument("--entity-id", required=True)
    cli.add_argument("--track", required=True, choices=("A", "B"))
    cli.add_argument("--size", required=True, metavar="WxH")
    cli.add_argument("--canonical", type=Path, help="Defaults to assets/raw/<entity_id>/canonical-base.png")
    source = cli.add_mutually_exclusive_group(required=True)
    source.add_argument("--manifest", type=Path)
    source.add_argument("--single-image", type=Path)
    cli.add_argument("--foot-baseline-y", type=int)
    cli.add_argument("--palette-limit", type=int, default=16)
    cli.add_argument("--mirror", action="store_true")
    cli.add_argument("--targets", nargs="+", choices=("godot", "phaser4"), default=["godot"])
    cli.add_argument("--contract", type=Path, help="Validate processed frames against an art contract")
    cli.add_argument("--fix-alpha", action="store_true", help="Threshold alpha when checking a contract")
    cli.add_argument("--fix-quantize", action="store_true", help="Snap colors to the contract palette")
    cli.add_argument("--json-out", type=Path, help="Optionally write a copy of the QA report")
    return cli.parse_args()


def png_bytes(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def chroma_clean(image):
    """Remove only border-connected magenta, then despill one adjacent pixel."""
    data = np.array(image.convert("RGBA"))
    r, g, b, a = data.transpose(2, 0, 1)
    key = (r >= 230) & (g <= 45) & (b >= 230)
    outside = a == 0
    eligible = np.pad(key | outside, 1, constant_values=True)
    width = eligible.shape[1]
    flat = eligible.ravel()
    flat[0] = False
    queue = deque([0])
    while queue:
        index = queue.popleft()
        y, x = divmod(index, width)
        for neighbor in (
            index - 1 if x else -1, index + 1 if x + 1 < width else -1,
            index - width if y else -1, index + width if y + 1 < eligible.shape[0] else -1,
        ):
            if neighbor >= 0 and flat[neighbor]:
                flat[neighbor] = False
                queue.append(neighbor)
    removed = (key | outside) & ~eligible[1:-1, 1:-1]
    a[:] = np.where(removed | (a < 128), 0, 255)
    mask = np.pad(a == 0, 1)
    edge = mask[:-2, 1:-1] | mask[2:, 1:-1] | mask[1:-1, :-2] | mask[1:-1, 2:]
    spill = edge & (a == 255) & ~key & (np.minimum(r, b).astype(int) - g > 45)
    excess = (np.minimum(r, b).astype(int) - g)[spill] // 2
    r[spill] -= excess.astype(np.uint8)
    b[spill] -= excess.astype(np.uint8)
    data[a == 0] = 0
    return data


def checkerboard(data):
    """Look for a repeated two-gray checker in a substantial opaque area."""
    rgb = data[:, :, :3]
    gray = (np.ptp(rgb, axis=2) <= 2) & (data[:, :, 3] == 255)
    values = rgb[:, :, 0]
    counts = np.bincount(values[gray], minlength=256)
    tones = np.argsort(counts)[-2:]
    if abs(int(tones[1]) - int(tones[0])) < 5 or counts[tones].min() < gray.size * 0.10:
        return False
    mask = ((values == tones[0]) | (values == tones[1])) & gray
    if mask.mean() < 0.35:
        return False
    for dy, dx in ((0, 1), (1, 0)):
        scores = []
        for step in range(1, min(64, values.shape[dy]) + 1):
            if dy:
                left, right = values[:-step], values[step:]
                both = mask[:-step] & mask[step:]
            else:
                left, right = values[:, :-step], values[:, step:]
                both = mask[:, :-step] & mask[:, step:]
            if both.sum() < mask.sum() * 0.48:
                break
            scores.append(np.mean(left[both] != right[both]))
        if not scores or max(scores) < 0.90:
            return False
    return True


def load_raw(root, path):
    raw = (root / "assets/raw").resolve()
    path = within(root, path)
    if not path.is_relative_to(raw) or path.suffix.lower() != ".png":
        raise ValueError(f"Pixel inputs must be PNGs under {raw}: {path}")
    with Image.open(path) as image:
        return chroma_clean(image)


def intervals(projection):
    edges = np.flatnonzero(np.diff(np.r_[False, projection, False]))
    return list(zip(edges[::2], edges[1::2]))


def split_frames(data, boxes=None):
    if boxes is None:
        occupied = data[:, :, 3] > 0
        boxes = [
            (left, top, right, bottom)
            for top, bottom in intervals(occupied.any(axis=1))
            for left, right in intervals(occupied[top:bottom].any(axis=0))
        ]
    frames = []
    height, width = data.shape[:2]
    for x1, y1, x2, y2 in boxes:
        if not (0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height):
            raise ValueError(f"Source box is outside the sheet: {(x1, y1, x2, y2)}")
        frame = Image.fromarray(data[y1:y2, x1:x2])
        box = frame.getbbox()
        if box is None:
            raise ValueError("Empty source frame")
        frames.append(frame.crop(box))
    return frames


def collect_frames(args, root, report):
    if args.single_image:
        entries = [{"name": "default", "image": str(args.single_image), "frames": 1,
                    "boxes": None, "fps": 1, "loop": False}]
    else:
        manifest = json.loads(within(root, args.manifest).read_text())
        entries = manifest["animations"]
    clips = {}
    for entry in entries:
        name = slug(entry["name"])
        if name in clips:
            raise ValueError(f"Duplicate animation: {name}")
        data = load_raw(root, entry["image"])
        if checkerboard(data):
            report["errors"].append(f"{name}: fake checkerboard detected in source")
        boxes = entry.get("boxes")
        if args.single_image:
            boxes = [(0, 0, data.shape[1], data.shape[0])]
        frames = split_frames(data, boxes)
        count = entry["frames"]
        fps = float(entry.get("fps", 12))
        loop = entry.get("loop", True)
        if not isinstance(count, int) or count < 1 or len(frames) != count:
            raise ValueError(f"{name}: found {len(frames)} of {count} frames. Check gutters or specify boxes.")
        if not np.isfinite(fps) or fps <= 0 or not isinstance(loop, bool):
            raise ValueError(f"{name}: fps must be positive and loop must be a boolean")
        clips[name] = {"frames": frames, "fps": fps, "loop": loop}
    if not clips:
        raise ValueError("At least one animation is required")
    return clips


def optional_backend(track):
    modules = ("pixeloe.legacy.pixelize", "pixeloe.pixelize") if track == "A" else ("proper_pixel_art",)
    for module in modules:
        try:
            return import_module(module)
        except (ImportError, OSError):
            continue
    return None


def outline_reduce(frame, size, backend):
    if backend is not None:
        rgb = np.asarray(frame)[:, :, :3]
        bgr = np.ascontiguousarray(rgb[:, :, ::-1])
        reduced = backend.pixelize(bgr, target_size=size, patch_size=8, color_matching=False, no_upscale=True)
        result = Image.fromarray(reduced[:, :, :3][:, :, ::-1]).resize(size, Image.Resampling.NEAREST)
    else:
        # Box-filter premultiplied RGB, then favor covered dark contour pixels.
        result = frame.resize(size, Image.Resampling.BOX)
        source = np.asarray(frame)
        dark = (source[:, :, :3].max(axis=2) <= 70) & (source[:, :, 3] == 255)
        coverage = np.array(Image.fromarray(dark.astype(np.uint8) * 255).resize(size, Image.Resampling.BOX))
        colors = np.array(result)
        colors[:, :, :3][coverage >= 65] = (0, 0, 0)
        result = Image.fromarray(colors)
    alpha = np.array(frame.getchannel("A").resize(size, Image.Resampling.BOX))
    result.putalpha(Image.fromarray(np.where(alpha >= 128, 255, 0).astype(np.uint8)))
    return result


def grid_lines(data, axis, target):
    length = data.shape[axis]
    if length <= target:
        return list(range(length + 1))
    edges = np.abs(np.diff(data.astype(np.int16), axis=axis)).max(axis=2)
    strength = edges.mean(axis=1 - axis)
    nominal = length / target
    best = (0.0, 0, 0)
    for period in range(max(2, round(nominal * 0.65)), max(3, round(nominal * 1.45) + 1)):
        for phase in range(period):
            peaks = strength[(phase - 1) % period::period]
            if len(peaks) >= 2:
                score = float(peaks.mean()) - abs(period - nominal) * strength.max() * 0.04
                if score > best[0]:
                    best = (score, period, phase)
    _, period, phase = best
    if not period:
        return np.rint(np.linspace(0, length, target + 1)).astype(int).tolist()
    return [0, *range(phase or period, length, period), length]


def mode_reduce(frame, size, backend):
    data = np.asarray(frame)
    if backend is not None:
        result = backend.pixelate(frame)
        lines = [
            sorted({0, span, *np.clip(np.rint(np.asarray(edges) / result.upscale_factor), 0, span).astype(int)})
            for edges, span in zip(result.mesh, frame.size)
        ]
    else:
        lines = []
    if not lines:
        lines = [grid_lines(data, 1, size[0]), grid_lines(data, 0, size[1])]
    xs, ys = lines
    snapped = np.zeros((len(ys) - 1, len(xs) - 1, 4), np.uint8)
    for row, (top, bottom) in enumerate(zip(ys, ys[1:])):
        for col, (left, right) in enumerate(zip(xs, xs[1:])):
            pixels = data[top:bottom, left:right].reshape(-1, 4)
            unique, counts = np.unique(pixels, axis=0, return_counts=True)
            snapped[row, col] = unique[np.argmax(counts)]
    return Image.fromarray(snapped).resize(size, Image.Resampling.NEAREST)


def palette_map(image, palette):
    data = np.array(image.convert("RGBA"))
    opaque = data[:, :, 3] == 255
    values, indexes = np.unique(data[opaque, :3], axis=0, return_inverse=True)
    delta = values[:, None, :].astype(np.int32) - palette[None, :, :]
    closest = np.argmin((delta * delta).sum(axis=2), axis=1)
    data[opaque, :3] = palette[closest[indexes.reshape(-1)]]
    data[~opaque] = 0
    return Image.fromarray(data)


def normalize(clips, cell, baseline, palette, track, report):
    width, height = cell
    frames = [frame for clip in clips.values() for frame in clip["frames"]]
    scale = min(1, (width - 2) / max(f.width for f in frames),
                (baseline - 1) / max(f.height for f in frames))
    report["scale"] = scale
    backend = optional_backend(track)
    report["backend"] = backend.__name__ if backend is not None else "builtin"
    reducer = outline_reduce if track == "A" else mode_reduce
    for clip in clips.values():
        rendered = []
        for frame in clip["frames"]:
            size = tuple(max(1, round(span * scale)) for span in frame.size)
            result = palette_map(reducer(frame, size, backend), palette)
            target = Image.new("RGBA", (width, height))
            target.paste(result, ((width - size[0]) // 2, baseline + 1 - size[1]))
            rendered.append(target)
        clip["frames"] = rendered


def quality(clips, baseline, palette, report):
    allowed = {tuple(int(channel) for channel in rgb) for rgb in palette}
    for name, clip in clips.items():
        bottoms = []
        for index, image in enumerate(clip["frames"]):
            data = np.asarray(image)
            alpha = data[:, :, 3]
            pixels = data[alpha == 255, :3]
            if not len(pixels):
                report["errors"].append(f"{name}/{index}: empty frame")
                continue
            touches = np.flatnonzero((alpha == 255).any(axis=1))[-1]
            bottoms.append(int(touches))
            colors = {tuple(rgb) for rgb in np.unique(pixels, axis=0)}
            if not colors <= allowed or len(colors) > len(palette):
                report["errors"].append(f"{name}/{index}: colors outside master palette")
            if np.any((alpha != 0) & (alpha != 255)):
                report["errors"].append(f"{name}/{index}: partial alpha")
            if checkerboard(data):
                report["errors"].append(f"{name}/{index}: fake checkerboard")
        report["animations"][name] = {
            "frames": len(clip["frames"]), "fps": clip["fps"], "loop": clip["loop"], "feet_y": bottoms,
        }
        if bottoms and (max(bottoms) - min(bottoms) >= 2 or max(abs(y - baseline) for y in bottoms) >= 2):
            report["errors"].append(f"{name}: foot baseline differs by at least two pixels")


def contract_quality(clips, path, args, report):
    # Keep the legacy CLI usable when scripts are copied without the core validators.
    validators = Path(__file__).resolve().parents[4] / "validators"
    sys.path.insert(0, str(validators))
    try:
        from validate_art import load_contract, validate_pixels
    finally:
        sys.path.pop(0)

    contract = load_contract(path)
    reports = {}
    report["art_contract"] = {"path": str(path), "animations": reports}
    for name, clip in clips.items():
        frames = clip["frames"]
        data = np.concatenate([np.asarray(frame) for frame in frames], axis=1)
        result = validate_pixels(
            data, contract, frames=len(frames),
            fix_alpha=args.fix_alpha, fix_quantize=args.fix_quantize,
        )
        reports[name] = result
        report["errors"].extend(f"{name}: {error}" for error in result["errors"])
        if args.fix_alpha or args.fix_quantize:
            clip["frames"] = [Image.fromarray(frame) for frame in np.split(data, len(frames), axis=1)]


def pack(clips, cell, entity, atlas_path):
    width, height = cell
    count = sum(len(clip["frames"]) for clip in clips.values())
    columns = min(count, 8)
    rows = (count + columns - 1) // columns
    atlas = Image.new("RGBA", (width * columns, height * rows))
    frames, resources, animations = {}, [], []
    for name, clip in clips.items():
        animation = []
        for index, image in enumerate(clip["frames"]):
            slot = len(frames)
            x, y = (slot % columns) * width, (slot // columns) * height
            atlas.paste(image, (x, y))
            bounds = {"x": x, "y": y, "w": width, "h": height}
            frames[f"{name}/{index:03d}"] = {
                "frame": bounds, "rotated": False, "trimmed": False,
                "spriteSourceSize": {"x": 0, "y": 0, "w": width, "h": height},
                "sourceSize": {"w": width, "h": height},
            }
            resources.append(f'[sub_resource type="AtlasTexture" id="Frame_{slot}"]\n'
                             f'atlas = ExtResource("1")\nregion = Rect2({x}, {y}, {width}, {height})\n'
                             'filter_clip = true\n')
            animation.append(f'{{"duration": 1.0, "texture": SubResource("Frame_{slot}")}}')
        loop = str(clip["loop"]).lower()
        animations.append(f'{{"frames": [{", ".join(animation)}], "loop": {loop}, '
                          f'"name": &"{name}", "speed": {clip["fps"]}}}')
    tres = (
        f'[gd_resource type="SpriteFrames" load_steps={count + 2} format=3]\n\n'
        f'[ext_resource type="Texture2D" path="res://{atlas_path}" id="1"]\n\n'
        + "\n".join(resources) + "\n[resource]\nanimations = ["
        + ",\n".join(animations) + "]\n"
    )
    meta = {"image": f"{entity}_atlas.png", "size": {"w": atlas.width, "h": atlas.height}, "scale": "1"}
    return png_bytes(atlas), json_bytes({"frames": frames, "meta": meta}), tres.encode()


def main():
    args = arguments()
    root = args.root.resolve()
    report_path = None
    report = {"passed": False, "errors": [], "animations": {}, "track": args.track}
    try:
        entity = slug(args.entity_id)
        out = within(root, Path("assets/generated") / entity)
        report_path = out / f"{entity}_qa_report.json"
        if (args.fix_alpha or args.fix_quantize) and not args.contract:
            raise ValueError("--fix-alpha and --fix-quantize require --contract")
        public = phaser_public(root, args.targets)
        cell = tuple(int(value) for value in args.size.lower().split("x"))
        low, high = (48, 128) if args.track == "A" else (16, 32)
        if len(cell) != 2 or not all(low <= span <= high for span in cell):
            raise ValueError(f"Track {args.track} requires each dimension between {low} and {high}")
        baseline = args.foot_baseline_y if args.foot_baseline_y is not None else cell[1] - 2
        if not 2 <= baseline < cell[1] or not 1 <= args.palette_limit <= 256:
            raise ValueError("Baseline must be inside the cell and palette limit must be between 1 and 256")
        canonical = load_raw(root, args.canonical or Path("assets/raw") / entity / "canonical-base.png")
        palette = np.unique(canonical[canonical[:, :, 3] == 255, :3], axis=0)
        if not 1 <= len(palette) <= args.palette_limit:
            raise ValueError(f"Canonical palette has {len(palette)} colors, limit {args.palette_limit}")
        if checkerboard(canonical):
            raise ValueError("Fake checkerboard detected in the canonical base")
        report.update({"cell": cell, "foot_baseline_y": baseline, "palette_colors": len(palette)})
        clips = collect_frames(args, root, report)
        normalize(clips, cell, baseline, palette, args.track, report)
        if args.mirror:
            for name, clip in list(clips.items()):
                left = name.removesuffix("_right") + "_left"
                if left in clips:
                    raise ValueError(f"Mirror would overwrite animation: {left}")
                clips[left] = {**clip, "frames": [frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                                                    for frame in clip["frames"]]}
        quality(clips, baseline, palette, report)
        if args.contract:
            contract_quality(clips, root / args.contract, args, report)
        if not report["errors"]:
            atlas_file = out / f"{entity}_atlas.png"
            atlas, phaser, tres = pack(clips, cell, entity, atlas_file.relative_to(root).as_posix())
            write_atomic(atlas_file, atlas)
            write_atomic(out / f"{entity}_phaser4.json", phaser)
            write_atomic(out / f"{entity}_frames.tres", tres)
            if public:
                destination = within(root, public / "generated" / entity)
                write_atomic(destination / atlas_file.name, atlas)
                write_atomic(destination / f"{entity}_phaser4.json", phaser)
            report["passed"] = True
    except (ValueError, OSError, KeyError, TypeError, RuntimeError, AttributeError, ImportError, IndexError) as error:
        report["errors"].append(str(error))
    if args.json_out and (root / args.json_out).resolve() != report_path:
        try:
            write_atomic(root / args.json_out, json_bytes(report))
        except OSError as error:
            report["passed"] = False
            report["errors"].append(str(error))
    if report_path:
        write_atomic(report_path, json_bytes(report))
        print(report_path)
    for error in report["errors"]:
        print(error, file=sys.stderr)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
