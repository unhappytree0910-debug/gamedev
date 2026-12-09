"""Shared project path and output rules. This module needs only the standard library."""

import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile


def slug(value):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", value):
        raise ValueError(f"Use a lowercase asset identifier: {value!r}")
    return value


def within(root, path):
    target = (root / path).resolve()
    if not target.is_relative_to(root):
        raise ValueError(f"Path must be inside the project: {path}")
    return target


def phaser_public(root, targets):
    if "phaser4" not in targets:
        return None
    workspace = root / "phaser4" if (root / "phaser4").is_dir() else root
    if not (workspace / "package.json").is_file():
        raise ValueError("Phaser target requires phaser4/package.json or a standalone Phaser project root")
    return within(root, workspace / "public/assets")


def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temp = Path(file.name)
        try:
            file.write(data)
            file.close()
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)
