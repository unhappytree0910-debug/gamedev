"""Compare the real desktop framebuffer to integer-scaled reference frames."""

import argparse
import json
from pathlib import Path
import shutil

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "build/evidence"
REFERENCES = ROOT / "tests/visual"
PHASES = ("idle","anticipation","impact","recovery")
SIZES = ((960,540),(1280,800))
LOGICAL = (320,180)


def compare(actual, expected, name):
    evidence = EVIDENCE / f"{name}-diff.png"
    evidence.unlink(missing_ok=True)
    with Image.open(EVIDENCE / actual) as capture:
        if capture.size != expected.size:
            return {"passed": False, "actual_size": capture.size, "expected_size": expected.size}
        diff = ImageChops.difference(capture.convert("RGB"),expected)
    difference = diff.getbbox()
    result = {"passed": difference is None, "changed_pixels": 0, "bounds": difference}
    if difference:
        diff.save(evidence)
        red, green, blue = diff.split()
        mask = ImageChops.lighter(ImageChops.lighter(red, green), blue)
        result["changed_pixels"] = diff.width * diff.height - mask.histogram()[0]
        result["diff"] = evidence.name
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--update", action="store_true")
    args = parser.parse_args()
    metadata = json.loads((EVIDENCE / "frames.json").read_text())
    names = [f"{phase}-{w}x{h}" for w,h in SIZES for phase in PHASES]
    if [frame["name"] for frame in metadata] != names:
        raise SystemExit("Expected the four reference scenes at both display sizes")
    metadata_matches = args.update or metadata == json.loads((REFERENCES / "frames.json").read_text())
    checks = {}
    for frame in metadata:
        stage = frame["phase"]
        width,height = frame["size"]
        name = frame["name"]
        source = EVIDENCE / f"{stage}-960x540-logical.png" if args.update else REFERENCES / f"{stage}.png"
        with Image.open(source) as reference:
            if reference.size != LOGICAL:
                raise SystemExit(f"Invalid reference size for {stage}")
            reference = reference.convert("RGB")
        scale = min(width // LOGICAL[0],height // LOGICAL[1])
        scaled = reference.resize((LOGICAL[0]*scale,LOGICAL[1]*scale),Image.Resampling.NEAREST)
        expected = Image.new("RGB",(width,height))
        expected.paste(scaled,((width-scaled.width)//2,(height-scaled.height)//2))
        checks[f"{name}-logical"] = compare(f"{name}-logical.png", reference, f"{name}-logical")
        checks[name] = compare(f"{name}.png", expected, name)
    failed = [name for name, result in checks.items() if not result["passed"]]
    report = {"passed": metadata_matches and not failed, "metadata_matches": metadata_matches,
              "baseline_update": args.update, "frames": checks}
    (EVIDENCE / "visual-quality.json").write_text(json.dumps(report, indent=2) + "\n")
    if not report["passed"]:
        failures = ([] if metadata_matches else ["fixture metadata changed"]) + failed
        raise SystemExit("Pixel comparison failed: " + ", ".join(failures))
    if args.update:
        for phase in PHASES:
            shutil.copyfile(EVIDENCE / f"{phase}-960x540-logical.png",REFERENCES / f"{phase}.png")
        shutil.copyfile(EVIDENCE / "frames.json",REFERENCES / "frames.json")
    print("Verified 4 fixed-tick frames at 3× and 4× with integer pixel scaling")


if __name__ == "__main__":
    main()
