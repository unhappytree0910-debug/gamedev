#!/usr/bin/env python3
"""Check the pixel grid, alpha, palette and frame baselines against an art contract."""

import argparse
import json
import math
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile

import numpy as np
from PIL import Image


DEFAULT_CONTRACT = Path(__file__).resolve().parents[1] / "contracts/default-pixel-2d.contract.json"


def load_contract(path):
    """Validate the contract without requiring a JSON Schema package at runtime."""
    contract = json.loads(path.read_text(encoding="utf-8"))
    fields = {
        "base_viewport", "ppu", "palette_hex", "max_delta_e", "alpha_mode",
        "max_alpha_fringe_ratio", "max_baseline_jitter_px", "routing",
    }
    if not isinstance(contract, dict) or contract.keys() != fields:
        raise ValueError("Art contract must contain exactly: " + ", ".join(sorted(fields)))
    viewport = contract["base_viewport"]
    if not isinstance(viewport, list) or len(viewport) != 2 or any(
        type(span) is not int or span < 1 for span in viewport
    ):
        raise ValueError("base_viewport must contain two positive integers")
    for field, minimum in (("ppu", 1), ("max_baseline_jitter_px", 0)):
        if type(contract[field]) is not int or contract[field] < minimum:
            raise ValueError(f"{field} must be an integer >= {minimum}")
    for field, maximum in (("max_delta_e", math.inf), ("max_alpha_fringe_ratio", 1)):
        value = contract[field]
        if type(value) not in (int, float) or not 0 <= value <= maximum or value == math.inf:
            raise ValueError(f"{field} must be finite and in the range [0, {maximum}]")
    palette = contract["palette_hex"]
    if not isinstance(palette, list) or not palette or any(
        not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color)
        for color in palette
    ) or len(set(palette)) != len(palette):
        raise ValueError("palette_hex must be a nonempty array of unique #RRGGBB colors")
    if contract["alpha_mode"] not in ("binary", "soft"):
        raise ValueError("alpha_mode must be binary or soft")
    routing = contract["routing"]
    if not isinstance(routing, dict) or not routing or any(
        not category or route not in ("pixelbolt", "pixel-asset-foundry")
        for category, route in routing.items()
    ):
        raise ValueError("routing must map asset categories to pixelbolt or pixel-asset-foundry")
    return contract


def palette_rgb(contract):
    return np.array(
        [tuple(bytes.fromhex(color[1:])) for color in contract["palette_hex"]], dtype=np.uint8
    )


def rgb_to_lab(rgb):
    """Decode sRGB and convert through XYZ with a D65 reference white."""
    srgb = rgb.astype(np.float64) / 255
    linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    matrix = np.array([
        [0.4124564, 0.3575761, 0.1804375],
        [0.2126729, 0.7151522, 0.0721750],
        [0.0193339, 0.1191920, 0.9503041],
    ])
    xyz = linear @ matrix.T / [0.95047, 1.0, 1.08883]
    delta = 6 / 29
    fx, fy, fz = np.where(xyz > delta**3, np.cbrt(xyz), xyz / (3 * delta**2) + 4 / 29).T
    return np.column_stack((116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)))


def check_palette(data, contract, fix):
    opaque = data[:, :, 3] == 255
    values, inverse, counts = np.unique(
        data[opaque, :3], axis=0, return_inverse=True, return_counts=True
    )
    palette = palette_rgb(contract)
    lab_palette = rgb_to_lab(palette)
    closest = np.empty(len(values), dtype=np.intp)
    distances = np.empty(len(values))
    # Compare unique colors in blocks to bound the size of the distance matrix.
    batch = max(1, 262144 // len(palette))
    for start in range(0, len(values), batch):
        stop = min(start + batch, len(values))
        offsets = rgb_to_lab(values[start:stop])[:, None, :] - lab_palette
        squared = np.einsum("ijk,ijk->ij", offsets, offsets)
        closest[start:stop] = nearest = squared.argmin(axis=1)
        distances[start:stop] = np.sqrt(squared[np.arange(stop - start), nearest])

    limit = contract["max_delta_e"]
    over = int(counts[distances > limit].sum())
    total = int(counts.sum())
    changed = 0
    if fix:
        snapped = palette[closest]
        changed = int(counts[np.any(values != snapped, axis=1)].sum())
        data[opaque, :3] = snapped[inverse.reshape(-1)]
    return {
        "opaque_pixels": total, "limit": limit,
        "out_of_palette_pixels": 0 if fix else over,
        "out_of_palette_ratio": 0 if fix or not total else over / total,
        "max_delta_e": 0.0 if fix else float(distances.max(initial=0)),
        "pixels_quantized": changed,
    }


def grid_evidence(edges):
    """Find runs with two adjacent gap sizes and a stable fractional period."""
    window = 8
    required_lines = min(3, len(edges))
    previous = {}
    for line in edges:
        positions = np.flatnonzero(line)
        gaps = np.diff(positions)
        current = {}
        if len(gaps) >= window:
            spans = np.lib.stride_tricks.sliding_window_view(gaps, window)
            short_count = (spans == spans.min(axis=1, keepdims=True)).sum(axis=1)
            candidates = np.flatnonzero(
                (np.ptp(spans, axis=1) == 1) & (short_count >= 2) & (short_count <= window - 2)
            )
            periods = spans[candidates].mean(axis=1)
            # Rounding a regularly spaced lattice confines phase error to one pixel.
            residual = spans[candidates].cumsum(axis=1) - periods[:, None] * np.arange(1, window + 1)
            for offset in np.flatnonzero(np.ptp(residual, axis=1) <= 1):
                index = candidates[offset]
                pattern = tuple(spans[index].tolist())
                key = (int(positions[index]), pattern)
                streak = previous.get(key, 0) + 1
                if streak == required_lines:
                    return {
                        "period_px": float(periods[offset]), "edge_gaps_px": list(pattern),
                        "aligned_scanlines": streak,
                    }
                current[key] = streak
        previous = current
    return None


def check_grid(data, *, inspect_blending=False):
    visible = data[:, :, 3] != 0
    flat = np.where(visible[:, :, None], data, 0)
    grids = {
        "x": grid_evidence(np.any(flat[:, 1:] != flat[:, :-1], axis=2)),
        "y": grid_evidence(np.any(flat[1:] != flat[:-1], axis=2).T),
    }
    opaque = data[:, :, 3] == 255
    if inspect_blending and opaque.any() and not all(grids.values()):
        # Interpolation can turn every pixel into an edge. When the palette
        # shows off-colors, look for transitions across the strongest RGB band.
        rgb = data[:, :, :3]
        colors = rgb[opaque].astype(np.int16)
        low, high = colors.min(axis=0), colors.max(axis=0)
        channel = int(np.argmax(high - low))
        band = rgb[:, :, channel] > (low[channel] + high[channel]) / 2
        crossings = {
            "x": (band[:, 1:] != band[:, :-1]) & opaque[:, 1:] & opaque[:, :-1],
            "y": ((band[1:] != band[:-1]) & opaque[1:] & opaque[:-1]).T,
        }
        for axis, evidence in grids.items():
            if evidence is None:
                grids[axis] = grid_evidence(crossings[axis])
                if grids[axis] is not None:
                    grids[axis]["edge_source"] = "color_midpoint"
    return grids


def validate_pixels(data, contract, *, frames=None, fix_alpha=False, fix_quantize=False):
    """Validate RGBA pixels, applying requested fixes to the supplied array."""
    if frames is not None and (frames < 1 or data.shape[1] % frames):
        raise ValueError("--frames must be positive and divide the image width into equal cells")
    errors = []
    alpha = data[:, :, 3]
    partial = (alpha > 0) & (alpha < 255)
    fixed = 0
    binary = contract["alpha_mode"] == "binary"
    if binary and fix_alpha:
        fixed = int(partial.sum())
        alpha[partial] = np.where(alpha[partial] >= 128, 255, 0)
        data[alpha == 0] = 0
    fringe = 0 if fixed else int(partial.sum())
    ratio = fringe / alpha.size
    fringe_limit = contract["max_alpha_fringe_ratio"]
    if binary and ratio > fringe_limit:
        errors.append("alpha_fringe: partial alpha ratio exceeds the contract limit")
    palette = check_palette(data, contract, fix_quantize)
    if palette["out_of_palette_pixels"]:
        errors.append("palette: opaque pixels exceed the CIELAB Delta E limit")

    frame_pixels = np.split(data, frames, axis=1) if frames is not None else [data]
    inspect_blending = palette["out_of_palette_pixels"] > 0
    grids = [check_grid(frame, inspect_blending=inspect_blending) for frame in frame_pixels]
    if any(any(grid.values()) for grid in grids):
        errors.append("mixel: non-integer color edge period detected")

    baseline = None
    if frames is not None:
        bottoms = []
        for frame in frame_pixels:
            occupied = np.flatnonzero(np.any(frame[:, :, 3] == 255, axis=1))
            bottoms.append(int(occupied[-1]) if occupied.size else None)
        limit = contract["max_baseline_jitter_px"]
        heights = [bottom for bottom in bottoms if bottom is not None]
        jitter = max(heights) - min(heights) if heights else None
        baseline = {"frame_bottoms_px": bottoms, "jitter_px": jitter, "limit_px": limit}
        if None in bottoms:
            errors.append("baseline: one or more frames have no opaque pixels")
        if jitter is not None and jitter > limit:
            errors.append("baseline: frame baseline spread exceeds the contract limit")

    return {
        "passed": not errors, "errors": errors,
        "checks": {
            "mixel": {"frames": grids},
            "alpha_fringe": {
                "mode": contract["alpha_mode"], "pixels": fringe, "ratio": ratio,
                "limit": fringe_limit, "pixels_fixed": fixed,
            },
            "palette": palette,
            "baseline": baseline,
        },
    }


def save_fixed_png(path, data):
    with NamedTemporaryFile(dir=path.parent, suffix=".png", delete=False) as file:
        temporary = Path(file.name)
    try:
        Image.fromarray(data).save(temporary, format="PNG")
        temporary.chmod(path.stat().st_mode & 0o777)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("image", type=Path)
    cli.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT)
    cli.add_argument("--frames", type=int, help="Number of equal cells in a horizontal strip")
    cli.add_argument("--fix-alpha", action="store_true", help="Threshold binary alpha in place at 128")
    cli.add_argument("--fix-quantize", action="store_true", help="Snap opaque colors to the palette in place")
    cli.add_argument("--json-out", type=Path)
    args = cli.parse_args(argv)
    if args.json_out and args.json_out.resolve() in {args.image.resolve(), args.contract.resolve()}:
        print("--json-out must differ from the image and contract paths", file=sys.stderr)
        return 1
    try:
        contract = load_contract(args.contract)
        image_path = args.image.resolve()
        with Image.open(image_path) as image:
            if (args.fix_alpha or args.fix_quantize) and (
                image.format != "PNG" or getattr(image, "n_frames", 1) != 1
            ):
                raise ValueError("In-place fixes require a single-image PNG")
            data = np.array(image.convert("RGBA"))
        report = validate_pixels(
            data, contract, frames=args.frames,
            fix_alpha=args.fix_alpha, fix_quantize=args.fix_quantize,
        )
        if report["checks"]["alpha_fringe"]["pixels_fixed"] or report["checks"]["palette"]["pixels_quantized"]:
            save_fixed_png(image_path, data)
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        report = {"passed": False, "errors": [str(error)], "checks": {}}
    report["image"] = str(args.image)
    output = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    try:
        if args.json_out:
            args.json_out.parent.mkdir(parents=True, exist_ok=True)
            args.json_out.write_text(output, encoding="utf-8")
        else:
            print(output, end="")
    except OSError as error:
        print(error, file=sys.stderr)
        return 1
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
