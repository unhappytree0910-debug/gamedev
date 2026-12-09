#!/usr/bin/env python3
"""Deploy and verify the harness files for one game engine."""

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
ENGINES = ("godot4", "phaser4")
SKILLS = Path(".agents/skills")
GUIDE = Path("AGENTS.md")
LOCK = Path(".harness-lock.json")
CONTRACT = Path("design/art.contract.json")
DEFAULT_CONTRACT = ROOT / "core/contracts/default-pixel-2d.contract.json"
SECTION = re.compile(
    r"^<!-- engine: (godot4|phaser4) -->\n(.*?)^<!-- /engine -->\n",
    re.MULTILINE | re.DOTALL,
)


def kind(path):
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return "missing"
    if stat.S_ISREG(mode):
        return "file"
    if stat.S_ISDIR(mode):
        return "directory"
    return "other"


def scan(directory, *, ignore_bytecode=False):
    """List descendants without following links."""
    for entry in sorted(directory.iterdir()):
        entry_kind = kind(entry)
        if ignore_bytecode and entry.name == "__pycache__" and entry_kind == "directory":
            continue
        yield entry, entry_kind
        if entry_kind == "directory":
            yield from scan(entry, ignore_bytecode=ignore_bytecode)


def manifest(engine):
    template = (ROOT / "core/AGENTS.template.md").read_text(encoding="utf-8")
    sections = SECTION.findall(template)
    guide = SECTION.sub(lambda match: match[2] if match[1] == engine else "", template)
    if sorted(name for name, _ in sections) != list(ENGINES) or "<!-- engine:" in guide:
        raise ValueError("Expected one template section per engine")

    files = {GUIDE: guide.rstrip().encode("utf-8") + b"\n"}
    directories = {SKILLS}
    for category in ("common", engine, "pipeline"):
        source = ROOT / "core/skills" / category
        if kind(source) != "directory":
            raise ValueError(f"Expected a skill directory at {source}")
        for item, item_kind in scan(source, ignore_bytecode=True):
            relative = item.relative_to(source)
            name = relative.parts[0]
            if len(relative.parts) == 1 and item_kind != "directory":
                raise ValueError(f"Expected a skill directory at {item}")
            if (name.startswith("godot") and category != "godot4"
                    or name.startswith("phaser4-") and category != "phaser4"):
                raise ValueError(f"Engine skill in the wrong category: {item}")
            destination = SKILLS / relative
            if destination in files or destination in directories:
                raise ValueError(f"Duplicate skill path: {relative}")
            if item_kind == "directory":
                directories.add(destination)
            elif item_kind == "file":
                files[destination] = item.read_bytes()
            else:
                raise ValueError(f"Expected a regular file or directory at {item}")

    lock = {
        "engine": engine,
        "files": {
            path.as_posix(): hashlib.sha256(data).hexdigest()
            for path, data in files.items()
        },
    }
    files[LOCK] = (json.dumps(lock, indent=2, sort_keys=True) + "\n").encode()
    return files, directories


def matches(path, data):
    return kind(path) == "file" and path.read_bytes() == data


def write_file(path, data):
    # Replace the destination only after the entire new file has been written.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(data)
            output.close()
            temporary.chmod(0o644)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def sync(engine, target, check):
    target = target.resolve()
    core = ROOT / "core"
    if target == ROOT or target == core or core in target.parents:
        raise ValueError("Choose a project target outside the harness source")

    if not check:
        target.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(target, os.O_RDONLY | os.O_DIRECTORY)
    try:
        # Lock the project directory so check mode can stay read-only.
        fcntl.flock(descriptor, fcntl.LOCK_SH if check else fcntl.LOCK_EX)
        files, directories = manifest(engine)
        contract = target / CONTRACT
        if kind(contract.parent) not in {"directory", "missing"}:
            raise ValueError(f"Expected a real directory at {contract.parent}")
        contract_kind = kind(contract)
        if contract_kind != "file" and (check or contract_kind != "missing"):
            raise ValueError(f"Expected a project art contract at {contract}")
        reconcile(target, files, directories, check)
        if contract_kind == "missing":
            contract.parent.mkdir(exist_ok=True)
            write_file(contract, DEFAULT_CONTRACT.read_bytes())
    finally:
        os.close(descriptor)


def reconcile(target, files, directories, check):
    for directory in (target / SKILLS.parent, target / SKILLS):
        if kind(directory) not in {"directory", "missing"}:
            raise ValueError(f"Expected a real directory at {directory}")

    existing = {}
    if (target / SKILLS).is_dir():
        existing = {path.relative_to(target): entry_kind for path, entry_kind in scan(target / SKILLS)}
    expected = {path: "directory" for path in directories if path != SKILLS}
    expected.update({path: "file" for path in files if path.is_relative_to(SKILLS)})

    if check:
        for path in sorted(existing.keys() | expected.keys()):
            if existing.get(path) != expected.get(path):
                raise ValueError(f"Unexpected, missing, or invalid skill path: {path}")
        for path, data in sorted(files.items()):
            if not matches(target / path, data):
                raise ValueError(f"Missing or changed file: {path}")
        return

    for path in (GUIDE, LOCK):
        if kind(target / path) == "directory":
            raise ValueError(f"Expected a file at {target / path}")
    for path in reversed(existing):
        if existing[path] != expected.get(path):
            entry = target / path
            if existing[path] == "directory":
                entry.rmdir()
            else:
                entry.unlink()
    for path in sorted(directories):
        (target / path).mkdir(parents=True, exist_ok=True)
    for path, data in files.items():
        if not matches(target / path, data):
            write_file(target / path, data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", choices=ENGINES, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        sync(args.engine, args.target, args.check)
    except (OSError, ValueError) as error:
        print(f"sync_harness: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
