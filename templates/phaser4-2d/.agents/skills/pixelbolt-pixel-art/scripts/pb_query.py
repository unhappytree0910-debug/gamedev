#!/usr/bin/env python3
"""Run the Pixelbolt query CLI from a separate vendor checkout."""

import os
from pathlib import Path
import subprocess
import sys


def vendor_root():
    override = os.environ.get("PIXELBOLT_ROOT")
    harness_root = os.environ.get("GAMEDEV_ROOT")
    if override:
        candidates = [Path(override).expanduser()]
    elif harness_root:
        candidates = [Path(harness_root).expanduser() / "vendor/pixelbolt-pixel-art"]
    else:
        candidates = [
            parent / "vendor/pixelbolt-pixel-art"
            for parent in Path(__file__).resolve().parents
            if (parent / "core/AGENTS.template.md").is_file()
        ]
    for candidate in candidates:
        if candidate.is_dir():
            return candidate.resolve()
    raise ValueError("Pixelbolt checkout missing. Set PIXELBOLT_ROOT or GAMEDEV_ROOT.")


def main():
    try:
        vendor = vendor_root()
        for relative in ("scripts/pb_query.py", "pb_query.py"):
            entry = (vendor / relative).resolve()
            if entry.is_relative_to(vendor) and entry.is_file() and entry != Path(__file__).resolve():
                return subprocess.call([sys.executable, str(entry), *sys.argv[1:]], cwd=vendor)
        raise ValueError(f"Could not find a Pixelbolt query script within {vendor}")
    except (OSError, ValueError) as error:
        print(f"pb_query: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
