#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)

usage() {
    printf 'Usage: %s godot|phaser4 game-name [projects-directory] [--pixel]\n' "$0" >&2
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
        --pixel)
            [[ "$variant" == starter && "$engine" == godot ]] || usage
            variant=pixel
            ;;
        -*) usage ;;
        *)
            [[ -z "$projects_dir" ]] || usage
            projects_dir=$argument
            ;;
    esac
done

case "$engine:$variant" in
    godot:*) tree=templates/godot ;;
    phaser4:starter) tree=templates/phaser4 ;;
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
git -C "$root" archive "$revision:templates/design" | tar -xf - -C "$stage"
git -C "$root" archive "$revision:$tree" | tar -xf - -C "$stage"

skills=(game-ui-composition pixel-asset-foundry gamedev-assets gamedev-playtest gamedev-release
    gamedev-pixel-and-viewport gamedev-audio gamedev-juice-and-vfx gamedev-data-and-save)
if [[ "$engine" == godot ]]; then
    skills+=(godot-game-development godot4-gdscript-guardrails godot-scene-resource-safety
        godot-headless-playtest godot-audio godot-input-viewport godot-vfx-shaders godot-data-save)
fi
if [[ "$variant" == pixel ]]; then
    skills+=(godot-pixel-harness)
fi
skill_paths=("${skills[@]/#/.agents/skills/}")
git -C "$root" archive "$revision" "${skill_paths[@]}" assets/raw/.gdignore | tar -xf - -C "$stage"

if [[ "$engine" == godot ]]; then
    git -C "$root" archive "$revision" \
        tools/install-godot.py tools/godot-release.json tools/build-web.sh | tar -xf - -C "$stage"
    if [[ "$variant" == pixel ]]; then
        git -C "$root" archive "$revision:templates/godot-pixel" | tar -xf - -C "$stage"
    else
        git -C "$root" archive "$revision" main.tscn src/smoke.gd src/smoke.gd.uid | tar -xf - -C "$stage"
    fi
    sed -i "s/^config\/name=.*/config\/name=\"$game_name\"/" "$stage/project.godot"
else
    phaser_skills=(phaser4-guardrails phaser4-lifecycle-scenes phaser4-rendering-vfx
        phaser4-physics phaser4-world-viewport-input)
    phaser_files=(phaser4/.nvmrc phaser4/.gitignore phaser4/tsconfig.json phaser4/vite.config.ts
        phaser4/index.html phaser4/src phaser4/docs/api-ref phaser4/licenses/phaser-skills-LICENSE.md
        "${phaser_skills[@]/#/phaser4/.agents/skills/}")
    git -C "$root" archive "$revision" "${phaser_files[@]}" | tar -xf - -C "$stage" --strip-components=1
    skills+=("${phaser_skills[@]}")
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

python3 - "$stage" "$revision" "${skills[@]}" <<'PY'
from pathlib import Path
import json
import sys

project, revision, *names = sys.argv[1:]
skills_dir = Path(project) / ".agents" / "skills"
skills = {name: (skills_dir / name / "VERSION").read_text().strip() for name in names}
lock = {"gamedev_commit": revision, "skills": skills}
(Path(project) / ".agents/skills-lock.json").write_text(json.dumps(lock, indent=2) + "\n")
PY

mv -nT -- "$stage" "$destination"
if [[ -d "$stage" ]]; then
    printf 'Project already exists at %s\n' "$destination" >&2
    exit 1
fi
printf '%s\n' "$destination"
