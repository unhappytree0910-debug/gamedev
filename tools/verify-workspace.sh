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
fi

if [[ "$target" != godot ]]; then
    bash tools/setup-workspace.sh phaser4
    node_bin=$(bash tools/install-phaser-node.sh)
    export PATH="$node_bin:$PATH"
    cd phaser4
    npm run lint
    npm run build
    npm run check:budget
    npm run test:e2e
    npm run test:extensions
fi
