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
    engine=$(python3 templates/godot4-2d/tools/install-godot.py)
    "$engine" --version
fi

if [[ "$target" != godot ]]; then
    node_bin=$(bash scripts/install-phaser-node.sh)
    (cd templates/phaser4-2d && PATH="$node_bin:$PATH" bash scripts/setup-cloud.sh "${options[@]}")
fi
