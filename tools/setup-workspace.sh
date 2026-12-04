#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
target="${1:-all}"
options=("${@:2}")
case "$target" in
    all|godot|phaser4) ;;
    *) printf 'Usage: %s [all|godot|phaser4] [--editors]\n' "$0" >&2; exit 2 ;;
esac
if [[ ${#options[@]} -gt 1 || ( ${#options[@]} -eq 1 && ( "${options[0]}" != --editors || "$target" == godot ) ) ]]; then
    printf 'Usage: %s [all|godot|phaser4] [--editors]\n' "$0" >&2
    exit 2
fi

if [[ "$target" != phaser4 ]]; then
    engine=$(python3 tools/install-godot.py)
    "$engine" --version
fi

if [[ "$target" != godot ]]; then
    if [[ ! -f phaser4/package.json || ! -f phaser4/package-lock.json ]]; then
        printf 'Phaser setup requires the original project and lockfile under phaser4/.\n' >&2
        exit 1
    fi
    node_bin=$(bash tools/install-phaser-node.sh)
    (cd phaser4 && PATH="$node_bin:$PATH" bash scripts/setup-cloud.sh "${options[@]}")
fi
