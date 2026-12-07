#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
root=$PWD
if [[ "$#" != 1 || ( "$1" != godot && "$1" != godot-pixel && "$1" != phaser4 ) ]]; then
    printf 'Usage: %s godot|godot-pixel|phaser4\n' "$0" >&2
    exit 2
fi
engine_type=$1

projects=$(mktemp -d)
trap 'rm -rf -- "$projects"' EXIT
if [[ "$engine_type" == godot-pixel ]]; then
    bash tools/install-workflow-skills.sh "$projects/skills"
    pixel=$(bash tools/new-game.sh godot PixelStarterCheck "$projects" --pixel)
    status=0
    (cd "$pixel" && make setup && make verify) || status=$?
    if [[ -d "$pixel/build/evidence" ]]; then
        mkdir -p evidence/generated/pixel-starter
        cp -a "$pixel/build/evidence/." evidence/generated/pixel-starter/
    fi
    exit "$status"
fi
starter=$(bash tools/new-game.sh "$engine_type" StarterCheck "$projects")
if [[ "$engine_type" == godot ]]; then
    engine=$(python3 tools/install-godot.py)
    (cd "$starter" && GAMEDEV_GODOT="$engine" bash tools/build-web.sh)
    timeout 20 "$engine" --headless --path "$starter" -- --smoke
    test -s "$starter/build/web/index.wasm"
    web_python=$(bash tools/setup-web-tests.sh)
    "$web_python" tools/verify-web.py --web-dir "$starter/build/web" --output evidence/generated/godot-starter
else
    node_bin=$(bash tools/install-phaser-node.sh "$starter")
    export PATH="$node_bin:$PATH"
    cd "$starter"
    npm ci --no-audit --no-fund
    npx --no-install playwright install chromium
    npm run verify
fi
