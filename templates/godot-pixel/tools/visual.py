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
    with Image.open(EVIDENCE / actual) as capture:
        if capture.size != expected.size:
            return False
        diff = ImageChops.difference(capture.convert("RGB"),expected)
    difference = diff.getbbox()
    evidence = EVIDENCE / f"{name}-diff.png"
    evidence.unlink(missing_ok=True)
    if difference:
        diff.save(evidence)
    return not difference


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--update", action="store_true")
    args = parser.parse_args()
    metadata = json.loads((EVIDENCE / "frames.json").read_text())
    names = [f"{phase}-{w}x{h}" for w,h in SIZES for phase in PHASES]
    if [frame["name"] for frame in metadata] != names:
        raise SystemExit("Expected the four reference scenes at both display sizes")
    if not args.update and metadata != json.loads((REFERENCES / "frames.json").read_text()):
        raise SystemExit("Fixture tick, seed, camera or capture configuration changed")
    failed = []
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
        if not compare(f"{name}-logical.png",reference,f"{name}-logical"):
            failed.append(f"{name} logical")
        if not compare(f"{name}.png",expected,name):
            failed.append(f"{name} physical")
    if failed:
        raise SystemExit("Pixel comparison failed: " + ", ".join(failed))
    if args.update:
        for phase in PHASES:
            shutil.copyfile(EVIDENCE / f"{phase}-960x540-logical.png",REFERENCES / f"{phase}.png")
        shutil.copyfile(EVIDENCE / "frames.json",REFERENCES / "frames.json")
    print("Verified 4 fixed-tick frames at 3× and 4× with integer pixel scaling")


if __name__ == "__main__":
    main()
