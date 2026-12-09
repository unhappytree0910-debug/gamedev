#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)

usage() {
    printf 'Usage: %s godot|phaser4 game-name [projects-directory] [--example]\n' "$0" >&2
    exit 2
}

if [[ "$#" -lt 2 || ! "$2" =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]*$ ]]; then
    usage
fi
engine=$1
game_name=$2
shift 2

projects_dir=
variant=starter
for argument in "$@"; do
    case "$argument" in
        --example)
            [[ "$variant" == starter ]] || usage
            variant=example
            ;;
        -*) usage ;;
        *)
            [[ -z "$projects_dir" ]] || usage
            projects_dir=$argument
            ;;
    esac
done

case "$engine:$variant" in
    godot:*) tree=core/starters/godot ;;
    phaser4:starter) tree=core/starters/phaser4 ;;
    phaser4:example) tree=templates/phaser4-2d ;;
    *) usage ;;
esac

revision=$(git -C "$root" rev-parse --verify HEAD)
if ! git -C "$root" cat-file -e "$revision:$tree" 2>/dev/null; then
    printf 'The template %s must be tracked in the current Gamedev commit.\n' "$tree" >&2
    exit 1
fi
projects_dir="${projects_dir:-$(dirname "$root")/projects}"
mkdir -p -- "$projects_dir"
projects_dir=$(cd "$projects_dir" && pwd)
destination="$projects_dir/$game_name"
if [[ -e "$destination" || -L "$destination" ]]; then
    printf 'Project already exists at %s\n' "$destination" >&2
    exit 1
fi

stage=$(mktemp -d "$projects_dir/.gamedev-new-XXXXXX")
trap 'rm -rf -- "$stage"' EXIT
git -C "$root" archive "$revision:$tree" | tar -xf - -C "$stage"

if [[ "$engine" == godot ]]; then
    git -C "$root" archive "$revision:templates/godot4-2d" \
        tools/install-godot.py tools/godot-release.json tools/build-web.sh | tar -xf - -C "$stage"
    if [[ "$variant" == example ]]; then
        git -C "$root" archive "$revision:core/starters/godot-relay" | tar -xf - -C "$stage"
    fi
    sed -i "s/^config\/name=.*/config\/name=\"$game_name\"/" "$stage/project.godot"
    harness_engine=godot4
else
    if [[ "$variant" == starter ]]; then
        git -C "$root" archive "$revision:templates/phaser4-2d" \
            .nvmrc .gitignore tsconfig.json vite.config.ts | tar -xf - -C "$stage"
    fi
    harness_engine=phaser4
    python3 - "$stage" "$game_name" <<'PY'
from pathlib import Path
import json
import sys

project = Path(sys.argv[1])
name = sys.argv[2].lower()
for file in ("package.json", "package-lock.json"):
    path = project / file
    manifest = json.loads(path.read_text())
    manifest["name"] = name
    if file == "package-lock.json":
        manifest["packages"][""]["name"] = name
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
PY
fi

harness_source="$stage/.harness-source"
mkdir "$harness_source"
git -C "$root" archive "$revision" core/skills core/AGENTS.template.md core/contracts/default-pixel-2d.contract.json scripts/sync_harness.py \
    | tar -xf - -C "$harness_source"
python3 "$harness_source/scripts/sync_harness.py" --engine "$harness_engine" --target "$stage"
rm -rf -- "$harness_source"

mv -nT -- "$stage" "$destination"
if [[ -d "$stage" ]]; then
    printf 'Project already exists at %s\n' "$destination" >&2
    exit 1
fi
printf '%s\n' "$destination"
