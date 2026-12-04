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
    cd phaser4
    npm run lint --if-present
    npm run typecheck --if-present
    npm run build
    npm test
fi
