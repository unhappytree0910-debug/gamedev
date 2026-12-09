#!/usr/bin/env python3
"""Check sensory evidence and new or changed game assets."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile

import numpy as np
from PIL import Image

from stitch_contact_sheet import CAPTURE_REGIONS_KEY, CELL_BACKGROUND, GRID_SIZE
from validate_art import DEFAULT_CONTRACT, load_contract, validate_pixels
from validate_audio import read_audio, validate_audio


ART_EXTENSIONS = {".png", ".webp", ".jpg", ".jpeg", ".bmp", ".gif", ".tga", ".tif", ".tiff"}
AUDIO_EXTENSIONS = {".wav", ".ogg", ".oga", ".opus", ".mp3", ".flac", ".aif", ".aiff"}
NON_ASSET_DIRS = {".agents", "docs", "evidence", "tests"}


def check_telemetry(path):
    telemetry = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(telemetry, dict):
        raise ValueError("Telemetry must be an object")

    errors = []
    reported = telemetry.get("errors")
    if not isinstance(reported, list):
        errors.append("errors must be an array")
    elif reported:
        errors.extend(f"Runtime error: {message}" for message in reported)

    orphans = telemetry.get("orphan_nodes")
    if type(orphans) is not int or orphans != 0:
        errors.append(f"orphan_nodes must be the integer 0 (got {orphans!r})")

    assertions = telemetry.get("assertions")
    if not isinstance(assertions, list):
        errors.append("assertions must be an array")
    else:
        for index, assertion in enumerate(assertions):
            if not isinstance(assertion, dict):
                errors.append(f"Assertion #{index} must be an object")
            elif assertion.get("passed") is not True:
                errors.append(f"Assertion #{index} failed: {assertion.get('name', '')} "
                              f"{assertion.get('detail', '')}".rstrip())
    return {"errors": errors, "assertions": len(assertions) if isinstance(assertions, list) else None}


def check_sheet(path):
    with Image.open(path) as image:
        if image.format != "PNG" or getattr(image, "n_frames", 1) != 1:
            raise ValueError("Contact sheet must be a single PNG image")
        width, height = image.size
        if any(span < GRID_SIZE * 2 or span % GRID_SIZE for span in image.size):
            raise ValueError(f"Invalid 3×3 contact sheet resolution: {width}×{height}")
        cell_width, cell_height = width // GRID_SIZE, height // GRID_SIZE
        if CAPTURE_REGIONS_KEY in image.info:
            regions = json.loads(image.info[CAPTURE_REGIONS_KEY])
            if not isinstance(regions, list) or len(regions) > GRID_SIZE**2:
                raise ValueError("Invalid contact sheet capture regions")
        else:
            regions = [
                [x, y, x + cell_width, y + cell_height]
                for y in range(0, height, cell_height)
                for x in range(0, width, cell_width)
            ]
        rgba = image.convert("RGBA")
        background = Image.new("RGBA", image.size, (*CELL_BACKGROUND, 255))
        visible = Image.alpha_composite(background, rgba).convert("RGB")
        for region in regions:
            if (not isinstance(region, list) or len(region) != 4
                    or any(type(edge) is not int for edge in region)):
                raise ValueError("Invalid contact sheet capture region")
            left, top, right, bottom = region
            if not (0 <= left < right <= width and 0 <= top < bottom <= height):
                raise ValueError("Contact sheet capture region is out of bounds")
        for region in regions:
            if any(low != high for low, high in visible.crop(region).getextrema()):
                return {"errors": [], "width": width, "height": height}
        return {"errors": ["Contact sheet is solid or blank in every cell"],
                "width": width, "height": height}


def git_output(project, *args):
    command = ["git", "-C", str(project), *args]
    result = subprocess.run(command, capture_output=True, check=False)
    if result.returncode:
        message = os.fsdecode(result.stderr).strip()
        raise ValueError(f"Could not enumerate changed assets: {message}")
    return result.stdout


def git_paths(project, *args):
    return {Path(os.fsdecode(name)) for name in git_output(project, *args).split(b"\0") if name}


def check_asset(path, contract, relative):
    if path.suffix.lower() in ART_EXTENSIONS:
        with Image.open(path) as image:
            return validate_pixels(np.array(image.convert("RGBA")), contract)

    samples, details = read_audio(path)
    folders = {part.lower() for part in relative.parent.parts}
    category = "bgm" if folders & {"bgm", "music"} else "sfx"
    loop = "loops" in folders or path.stem.lower().endswith(".loop")
    return validate_audio(samples, details, category, loop=loop)


def check_assets(project, base, output):
    contract_path = project / "design/art.contract.json"
    if not contract_path.exists():
        contract_path = DEFAULT_CONTRACT
    contract = load_contract(contract_path)
    repository = Path(os.fsdecode(git_output(project, "rev-parse", "--show-toplevel")).rstrip("\n"))
    prefix = project.relative_to(repository)
    # Detect exact moves across the repository, including assets moved into a template.
    changed = git_paths(repository, "diff", "--no-ext-diff", "--find-renames=100%",
                        "--name-only", "-z", "--diff-filter=ACMT", "--end-of-options", base, "--")
    paths = {path.relative_to(prefix) for path in changed if path.is_relative_to(prefix)}
    paths |= git_paths(project, "ls-files", "--others", "--exclude-standard", "-z", "--", ".")
    results = {}
    evidence_inside_project = project in output.parents
    for relative in sorted(paths):
        if relative.parts[0] in NON_ASSET_DIRS:
            continue
        if relative.suffix.lower() not in ART_EXTENSIONS | AUDIO_EXTENSIONS:
            continue
        path = project / relative
        if evidence_inside_project and path.is_relative_to(output):
            continue
        if path.is_symlink() or not path.resolve().is_relative_to(project):
            results[relative.as_posix()] = {"passed": False, "errors": ["Expected a local asset file"]}
        else:
            results[relative.as_posix()] = run_check(check_asset, path, contract, relative)
    return {
        "errors": [f"{name}: {error}" for name, result in results.items() for error in result["errors"]],
        "contract": str(contract_path),
        "base": base,
        "files": results,
    }


def run_check(check, *args):
    try:
        result = check(*args)
    except (OSError, ValueError, RuntimeError, Image.DecompressionBombError) as error:
        result = {"errors": [str(error)]}
    return {**result, "passed": not result["errors"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True, help="Game project directory")
    parser.add_argument("--output-dir", type=Path, required=True, help="Sensory evidence and report directory")
    parser.add_argument("--base", default="HEAD", help="Compare assets against this Git revision")
    parser.add_argument("--assets-only", action="store_true", help="Run the fast asset checks only")
    args = parser.parse_args(argv)
    project, output = args.project.resolve(), args.output_dir.resolve()
    checks = {}
    if not args.assets_only:
        checks["telemetry"] = run_check(check_telemetry, output / "telemetry.json")
        checks["contact_sheet"] = run_check(check_sheet, output / "contact_sheet.png")
    checks["assets"] = run_check(check_assets, project, args.base, output)
    passed = all(check["passed"] for check in checks.values())
    report = {"passed": passed, "checks": checks}
    try:
        output.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=output, delete=False) as stream:
            temporary = Path(stream.name)
        try:
            temporary.write_text(json.dumps(report, indent=2, ensure_ascii=True, allow_nan=False) + "\n",
                                 encoding="utf-8")
            temporary.replace(output / "hard_gate_report.json")
        finally:
            temporary.unlink(missing_ok=True)
    except OSError as error:
        print(f"hard_gate: {error}", file=sys.stderr)
        return 1
    for name, check in checks.items():
        for error in check["errors"]:
            print(f"{name}: {error}", file=sys.stderr)
    print(f"Hard gate {'passed' if passed else 'failed'}: {output / 'hard_gate_report.json'}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
