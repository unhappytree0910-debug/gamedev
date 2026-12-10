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
    native_timeout=${GAMEDEV_GODOT_NATIVE_TIMEOUT:-60s}
    timeout --kill-after=5s "$native_timeout" "$engine" --headless --path . res://tests/ui_showcase.tscn -- --verify-ui || {
        status=$?
        if [[ "$status" == 124 || "$status" == 137 ]]; then
            printf 'Godot native UI verification timed out after %s.\n' "$native_timeout" >&2
        else
            printf 'Godot native UI verification failed (exit %s).\n' "$status" >&2
        fi
        exit "$status"
    }
    web_python=$(bash tools/setup-web-tests.sh)
    "$web_python" tools/verify-web.py --web-dir build/web
fi

if [[ "$target" != godot ]]; then
    node_bin=$(bash tools/install-phaser-node.sh)
    (cd phaser4 && PATH="$node_bin:$PATH" bash scripts/setup-cloud.sh --verify)
fi
