#!/usr/bin/env python3
"""Install the pinned Godot editor and export templates for a selected target."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlopen
import zipfile


LOCK = json.loads(Path(__file__).with_name("godot-release.json").read_text())
VERSION = LOCK["version"]
DATA_HOME = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")


def has_digest(path, expected):
    if not path.is_file():
        return False
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest() == expected


def matches_build(path):
    if not path or not Path(path).is_file():
        return False
    try:
        output = subprocess.check_output([path, "--version"], text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return False
    return output.strip() == LOCK["build"]


def ensure_editor():
    cache = DATA_HOME / "gamedev" / "godot" / VERSION
    cached_editor = cache / "godot"
    for candidate in (os.environ.get("AFTERLIGHT_GODOT"), shutil.which("godot"), cached_editor):
        if matches_build(candidate):
            return Path(candidate).resolve()
    if platform.system() != "Linux" or platform.machine() not in {"x86_64", "amd64"}:
        raise RuntimeError(f"Install Godot {VERSION} for this platform and add it to PATH")

    asset = f"Godot_v{VERSION}-stable_linux.x86_64"
    url = f"https://github.com/godotengine/godot-builds/releases/download/{VERSION}-stable/{asset}.zip"
    cache.mkdir(parents=True, exist_ok=True)
    print(f"Downloading Godot {VERSION}", file=sys.stderr)
    with tempfile.TemporaryDirectory(dir=cache) as work:
        archive = Path(work) / "editor.zip"
        with urlopen(url, timeout=60) as response, archive.open("wb") as output:
            shutil.copyfileobj(response, output)
        if not has_digest(archive, LOCK["linux_editor_sha256"]):
            raise RuntimeError("Godot editor checksum mismatch")
        with zipfile.ZipFile(archive) as release:
            editor = Path(release.extract(asset, work))
        editor.chmod(0o755)
        if not matches_build(editor):
            raise RuntimeError("The downloaded editor did not report the pinned Godot build")
        editor.replace(cached_editor)
    return cached_editor


def fetch_range(url, first, last, archive_length):
    expected = f"bytes {first}-{last}/{archive_length}"
    size = last - first + 1
    with tempfile.TemporaryDirectory() as work:
        chunk = Path(work) / "range"
        response = subprocess.run([
            "curl", "--fail", "--silent", "--show-error", "--location", "--max-time", "90",
            "--range", f"{first}-{last}", "--max-filesize", str(size), "--output", str(chunk),
            "--write-out", "%{http_code}\n%header{content-range}", url,
        ], stdout=subprocess.PIPE, text=True, check=True)
        if response.stdout.splitlines() != ["206", expected]:
            raise RuntimeError(f"Godot release server did not return range {expected}")
        data = chunk.read_bytes()
        if len(data) != size:
            raise RuntimeError("Incomplete Godot release download")
        return data


def ensure_templates(entries):
    template_dir = DATA_HOME / "godot" / "export_templates" / f"{VERSION}.stable"
    needed = [entry for entry in entries
              if not has_digest(template_dir / entry["name"], entry["sha256"])]
    if not needed:
        return

    archive_length = LOCK["export_archive_length"]
    # ZIP's end record and this release's central directory fit in the last 65,557 bytes.
    directory_offset = archive_length - 65557
    url = f"https://downloads.godotengine.org/?version={VERSION}&flavor=stable&slug=export_templates.tpz"
    template_dir.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {len(needed)} pinned Godot export templates", file=sys.stderr)
    with tempfile.TemporaryDirectory(dir=template_dir) as work:
        archive = Path(work) / "entries.tpz"
        with archive.open("wb") as output:
            output.seek(directory_offset)
            output.write(fetch_range(url, directory_offset, archive_length - 1, archive_length))
            for entry in needed:
                first = entry["first_byte"]
                output.seek(first)
                output.write(fetch_range(url, first, entry["last_byte"], archive_length))
        with zipfile.ZipFile(archive) as release:
            for entry in needed:
                name = entry["name"]
                info = release.getinfo(f"templates/{name}")
                if info.header_offset != entry["first_byte"]:
                    raise RuntimeError(f"Unexpected Godot release entry for {name}")
                staged = Path(work) / name
                with release.open(info) as source, staged.open("wb") as target:
                    shutil.copyfileobj(source, target)
                if not has_digest(staged, entry["sha256"]):
                    raise RuntimeError(f"Godot template checksum mismatch for {name}")
                if name.endswith(".x86_64"):
                    staged.chmod(0o755)
                staged.replace(template_dir / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=("web","desktop","editor"), default="web")
    args = parser.parse_args()
    try:
        engine = ensure_editor()
        if args.target != "editor":
            ensure_templates(LOCK[f"{args.target}_templates"])
        print(engine)
    except (OSError, RuntimeError, subprocess.SubprocessError, zipfile.BadZipFile) as error:
        sys.exit(f"Godot setup: {error}")
