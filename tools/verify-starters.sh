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

cmp "templates/$engine_type/AGENTS.md" "$starter/AGENTS.md"
shared_skill=.agents/skills/game-ui-composition
for project in "$starter" "$example"; do
    cmp "$shared_skill/SKILL.md" "$project/$shared_skill/SKILL.md"
    cmp "$shared_skill/VERSION" "$project/$shared_skill/VERSION"
done
python3 - "$(git rev-parse HEAD)" "$(<"$shared_skill/VERSION")" "$starter" "$example" <<'PY'
import json
from pathlib import Path
import sys

revision, version, *projects = sys.argv[1:]
for project in projects:
    lock_path = Path(project) / ".agents/skills-lock.json"
    lock = json.loads(lock_path.read_text())
    if lock["gamedev_commit"] != revision or lock["skills"]["game-ui-composition"] != version:
        raise SystemExit(f"{lock_path} does not record game-ui-composition {version} at {revision}")
    print(f"{Path(project).name}: game-ui-composition {version}")
PY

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
else
    cmp "$root/phaser4/src/MainScene.ts" "$example/src/MainScene.ts"
    test ! -e "$starter/src/MainScene.ts"
    node_bin=$(bash tools/install-phaser-node.sh "$starter")
    export PATH="$node_bin:$PATH"
    cd "$starter"
    npm ci --no-audit --no-fund
    npx --no-install playwright install chromium
    npm run verify
fi
