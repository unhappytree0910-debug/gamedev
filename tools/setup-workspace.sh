#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
target="${1:-all}"
case "$target" in
    all|godot|phaser4) ;;
    *) printf 'Usage: %s [all|godot|phaser4]\n' "$0" >&2; exit 2 ;;
esac

if [[ "$target" != phaser4 ]]; then
    engine=$(python3 tools/install-godot.py)
    "$engine" --version
fi

if [[ "$target" != godot ]]; then
    if [[ ! -f phaser4/package.json || ! -f phaser4/package-lock.json ]]; then
        printf 'Phaser setup requires the original project and lockfile under phaser4/.\n' >&2
        exit 1
    fi
    (cd phaser4 && npm ci)
fi
