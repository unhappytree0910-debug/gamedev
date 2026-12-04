#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
if [[ "$#" -lt 2 || "$#" -gt 3 || ! "$2" =~ ^[a-zA-Z0-9][a-zA-Z0-9_-]*$ ]]; then
    printf 'Usage: %s godot|phaser4 game-name [projects-directory]\n' "$0" >&2
    exit 2
fi

case "$1" in
    godot) tree=templates/godot ;;
    phaser4) tree=phaser4 ;;
    *) printf 'Unknown engine %s. Choose godot or phaser4.\n' "$1" >&2; exit 2 ;;
esac

if ! git -C "$root" cat-file -e "HEAD:$tree" 2>/dev/null; then
    printf 'The template %s must be tracked in the current Gamedev commit.\n' "$tree" >&2
    exit 1
fi

projects_dir="${3:-$(dirname "$root")/projects}"
mkdir -p -- "$projects_dir"
projects_dir=$(cd "$projects_dir" && pwd)
destination="$projects_dir/$2"
if [[ -e "$destination" || -L "$destination" ]]; then
    printf 'Project already exists at %s\n' "$destination" >&2
    exit 1
fi

stage=$(mktemp -d "$projects_dir/.gamedev-new-XXXXXX")
trap 'rm -rf -- "$stage"' EXIT
git -C "$root" archive "HEAD:$tree" | tar -xf - -C "$stage"
skill=.agents/skills/game-ui-composition/SKILL.md
if [[ ! -f "$stage/$skill" ]]; then
    mkdir -p -- "$stage/$(dirname "$skill")"
    git -C "$root" show "HEAD:$skill" > "$stage/$skill"
fi
if [[ "$1" == godot ]]; then
    sed -i "s/^config\/name=.*/config\/name=\"$2\"/" "$stage/project.godot"
else
    python3 - "$stage" "$2" <<'PY'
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

mv -nT -- "$stage" "$destination"
if [[ -d "$stage" ]]; then
    printf 'Project already exists at %s\n' "$destination" >&2
    exit 1
fi
printf '%s\n' "$destination"
