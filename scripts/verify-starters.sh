#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
root=$PWD
if [[ "$#" != 1 || ( "$1" != godot && "$1" != phaser4 ) ]]; then
    printf 'Usage: %s godot|phaser4\n' "$0" >&2
    exit 2
fi
engine_type=$1

projects=$(mktemp -d)
trap 'rm -rf -- "$projects"' EXIT
starter=$(bash scripts/new-game.sh "$engine_type" StarterCheck "$projects")
example=$(bash scripts/new-game.sh "$engine_type" ExampleCheck "$projects" --example)

if [[ "$engine_type" == godot ]]; then
    engine=$(python3 templates/godot4-2d/tools/install-godot.py)
    "$engine" --headless --path "$starter" --quit-after 2
    (cd "$starter" && AFTERLIGHT_GODOT="$engine" bash tools/build-web.sh)
    test -s "$starter/build/web/index.wasm"
    (cd "$example" && AFTERLIGHT_GODOT="$engine" bash tools/build-web.sh)
    web_python=$(bash scripts/setup-web-tests.sh)
    "$web_python" scripts/measure-mobile-web.py godot --web-dir "$example/build/web" \
        --runs 1 --sample-seconds 1 --output templates/godot4-2d/evidence/generated/relay-check.json \
        --screenshot templates/godot4-2d/evidence/generated/relay-check.png
else
    cmp "$root/templates/phaser4-2d/src/MainScene.ts" "$example/src/MainScene.ts"
    test ! -e "$starter/src/MainScene.ts"
    node_bin=$(bash scripts/install-phaser-node.sh "$starter")
    export PATH="$node_bin:$PATH"
    cd "$starter"
    npm ci --no-audit --no-fund
    if [[ -z "${PLAYWRIGHT_CHROMIUM_EXECUTABLE:-}" ]]; then
        npx --no-install playwright install chromium
    fi
    npm run verify
fi
