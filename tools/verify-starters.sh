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
starter=$(bash tools/new-game.sh "$engine_type" StarterCheck "$projects")
example=$(bash tools/new-game.sh "$engine_type" ExampleCheck "$projects" --example)
pixel_art=$(bash tools/new-game.sh "$engine_type" PixelArtCheck "$projects" --pixel-art)

if [[ "$engine_type" == godot ]]; then
    engine=$(python3 tools/install-godot.py)
    "$engine" --headless --path "$starter" --quit-after 2
    (cd "$starter" && AFTERLIGHT_GODOT="$engine" bash tools/build-web.sh)
    test -s "$starter/build/web/index.wasm"
    (cd "$example" && AFTERLIGHT_GODOT="$engine" bash tools/build-web.sh)
    web_python=$(bash tools/setup-web-tests.sh)
    "$web_python" tools/measure-mobile-web.py godot --web-dir "$example/build/web" \
        --runs 1 --sample-seconds 1 --output evidence/generated/relay-check.json \
        --screenshot evidence/generated/relay-check.png
    cp templates/pixel-art/godot-probe.gd "$pixel_art/pixel_probe.gd"
    cat > "$pixel_art/main.tscn" <<'EOF'
[gd_scene format=3]

[ext_resource type="Script" path="res://pixel_probe.gd" id="1"]

[node name="PixelProbe" type="Node2D"]
script = ExtResource("1")
EOF
    (cd "$pixel_art" && AFTERLIGHT_GODOT="$engine" bash tools/build-web.sh)
    "$web_python" tools/verify-pixel-art.py "$pixel_art/build/web"
else
    cmp "$root/phaser4/src/MainScene.ts" "$example/src/MainScene.ts"
    test ! -e "$starter/src/MainScene.ts"
    node_bin=$(bash tools/install-phaser-node.sh "$starter")
    export PATH="$node_bin:$PATH"
    for project in "$starter" "$pixel_art"; do
        (
            cd "$project"
            npm ci --no-audit --no-fund
            if [[ -z "${PLAYWRIGHT_CHROMIUM_EXECUTABLE:-}" ]]; then
                npx --no-install playwright install chromium
            fi
            npm run verify
        )
    done
fi
