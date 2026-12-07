#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
    godot) web_dir=build/web ;;
    phaser4) web_dir=phaser4/dist ;;
    *) printf 'Usage: %s godot|phaser4\n' "$0" >&2; exit 2 ;;
esac

python=$(bash tools/setup-web-tests.sh)
evidence="evidence/generated/quality/$1"
"$python" tools/measure-mobile-web.py "$1" --web-dir "$web_dir" \
    --runs 3 --sample-seconds 2 --budget tools/web-quality-budgets.json \
    --output "$evidence/browser.json" --screenshot "$evidence/mobile-active.png"
