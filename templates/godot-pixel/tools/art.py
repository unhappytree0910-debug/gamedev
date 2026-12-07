"""Install LibreSprite and build reproducible runtime assets from editable cels."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.3"
SHA256 = "fd90bddda8135fe00f4a9a9c8c9ebd48f9b07e8782ab269be5c9efb1a851af30"
DATA = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
CACHE = DATA / "gamedev/libresprite" / VERSION
ENV = dict(os.environ, SDL_VIDEODRIVER="dummy")


def editor():
    override = os.environ.get("LIBRESPRITE")
    path = override or shutil.which("libresprite") or str(CACHE / "AppRun")
    try:
        version = subprocess.check_output([path, "--version"], env=ENV, text=True)
    except FileNotFoundError as error:
        raise SystemExit("LibreSprite is missing. Run make setup or set LIBRESPRITE.") from error
    if not re.search(rf"^LibreSprite {re.escape(VERSION)}$", version, re.M):
        raise SystemExit(f"Expected LibreSprite {VERSION}")
    return path


def install():
    if os.environ.get("LIBRESPRITE") or shutil.which("libresprite") or (CACHE / "AppRun").is_file():
        editor()
        return
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=CACHE.parent) as stage:
        image = Path(stage) / "libresprite.AppImage"
        url = f"https://github.com/LibreSprite/LibreSprite/releases/download/v{VERSION}/libresprite-v{VERSION}-linux-x86_64.AppImage"
        subprocess.run(["curl","-fsSL","--retry","2","-o",image,url], check=True)
        with image.open("rb") as stream:
            if hashlib.file_digest(stream,"sha256").hexdigest() != SHA256:
                raise SystemExit("LibreSprite release checksum mismatch")
        image.chmod(0o755)
        subprocess.run([image,"--appimage-extract"],cwd=stage,stdout=subprocess.DEVNULL,check=True)
        try:
            (Path(stage) / "squashfs-root").rename(CACHE)
        except OSError:
            if not (CACHE / "AppRun").is_file():
                raise
    editor()


def build_sprite(path, spec):
    name = spec["id"]
    width, height = spec["size"]
    px, py = spec["pivot"]
    if not (0 <= px < width and 0 < py <= height):
        raise SystemExit(f"{name}: pivot is outside the cel")
    if any(not (0 <= x < width and 0 <= y < height) for x,y in spec["sockets"].values()):
        raise SystemExit(f"{name}: socket is outside the cel")
    sheet = path / f"{name}.png"
    metadata = path / f"{name}.json"
    subprocess.run([editor(),"-b","--list-tags",ROOT / "art" / spec["source"],
                    "--sheet-type","horizontal","--format","json-array","--sheet",sheet,"--data",metadata],
                   env=ENV,stdout=subprocess.DEVNULL,check=True)
    result = json.loads(metadata.read_text())
    frames = result["frames"]
    rgba = Image.open(sheet).convert("RGBA")
    if not frames or rgba.size != (len(frames) * width,height):
        raise SystemExit(f"{name}: every cel must keep its original canvas size")
    clips = {}
    covered = []
    for tag in result["meta"].get("frameTags",[]):
        key = tag["name"]
        if key in clips or tag["direction"] != "forward" or tag["from"] > tag["to"]:
            raise SystemExit(f"{name}: invalid tag {key}")
        clips[key] = []
        planted = None
        for i in range(tag["from"],tag["to"] + 1):
            covered.append(i)
            x = width * i
            raw = frames[i]
            if raw["trimmed"] or raw["rotated"] or raw["frame"] != {"x":x,"y":0,"w":width,"h":height}:
                raise SystemExit(f"{name}: cel {i} changed its alignment")
            alpha = rgba.crop((x,0,x+width,height)).getchannel("A")
            if not alpha.getbbox() or not set(alpha.get_flattened_data()) <= {0,255}:
                raise SystemExit(f"{name}: cel {i} needs a silhouette and hard pixel edges")
            if key in spec["planted"]:
                row = alpha.crop((0,py-1,width,py)).tobytes()
                if alpha.getbbox()[3] != py or (planted is not None and row != planted):
                    raise SystemExit(f"{name}: cel {i} moves the planted feet")
                planted = row
            duration = int(raw["duration"])
            if duration <= 0:
                raise SystemExit(f"{name}: cel {i} has no duration")
            clips[key].append({"x":x,"ms":duration})
    if list(clips) != spec["clips"] or covered != list(range(len(frames))):
        raise SystemExit(f"{name}: tags must cover all cels once in manifest order")
    sheet.unlink()
    rgba.save(sheet)
    runtime = {"size":[width,height],"pivot":[px,py],"sockets":spec["sockets"],"clips":clips}
    metadata.write_text(json.dumps(runtime,indent=2) + "\n")
    return sheet,metadata


def same_pixels(first, second):
    with Image.open(first) as a, Image.open(second) as b:
        return (a.size,a.mode,a.tobytes()) == (b.size,b.mode,b.tobytes())


def artwork(write):
    specs = json.loads((ROOT / "art/sprites.json").read_text())["sprites"]
    with TemporaryDirectory() as stage:
        outputs = [file for spec in specs for file in build_sprite(Path(stage),spec)]
        drift = []
        for source in outputs:
            shipped = ROOT / "assets" / source.name
            same = same_pixels if source.suffix == ".png" else lambda a,b: a.read_bytes() == b.read_bytes()
            if not shipped.is_file() or not same(source,shipped):
                drift.append(source.name)
                if write:
                    shutil.copyfile(source,shipped)
        if drift and not write:
            raise SystemExit("Generated assets differ. Run make art: " + ", ".join(drift))
    print(f"Verified {len(specs)} sprite sources and {len(outputs)} generated assets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("install","write","check"))
    args = parser.parse_args()
    if args.mode == "install":
        install()
    else:
        artwork(args.mode == "write")
