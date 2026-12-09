#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
target="${1:-all}"
case "$target" in
    all|godot|phaser4) ;;
    *) printf 'Usage: %s [all|godot|phaser4]\n' "$0" >&2; exit 2 ;;
esac

if [[ "$target" != phaser4 ]]; then
    engine=$(python3 templates/godot4-2d/tools/install-godot.py)
    web_python=$(bash scripts/setup-web-tests.sh)
    (
        cd templates/godot4-2d
        AFTERLIGHT_GODOT="$engine" bash tools/build-web.sh
        "$engine" --headless --path . res://tests/ui_showcase.tscn -- --verify-ui
        "$web_python" ../../scripts/verify-web.py --web-dir build/web
    )
fi

if [[ "$target" != godot ]]; then
    node_bin=$(bash scripts/install-phaser-node.sh)
    (cd templates/phaser4-2d && PATH="$node_bin:$PATH" npm run verify)
fi
