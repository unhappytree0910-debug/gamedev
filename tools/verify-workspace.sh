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
    AFTERLIGHT_GODOT="$engine" bash tools/build-web.sh
    "$engine" --headless --path . res://tests/ui_showcase.tscn -- --verify-ui
    web_python=$(bash tools/setup-web-tests.sh)
    "$web_python" tools/verify-web.py --web-dir build/web
fi

if [[ "$target" != godot ]]; then
    bash tools/setup-workspace.sh phaser4
    node_bin=$(bash tools/install-phaser-node.sh)
    (cd phaser4 && PATH="$node_bin:$PATH" npm run verify)
fi
