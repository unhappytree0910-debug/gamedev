#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)

usage() {
    printf 'Usage: %s godot|phaser4 game-name [projects-directory] [--example|--pixel]\n' "$0" >&2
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
    phaser4:example) tree=phaser4 ;;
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

shared_skill=.agents/skills/game-ui-composition
git -C "$root" archive "$revision" "$shared_skill/SKILL.md" "$shared_skill/VERSION" | tar -xf - -C "$stage"
skill_version=$(<"$stage/$shared_skill/VERSION")
pixel_skill_version=

if [[ "$engine" == godot ]]; then
    git -C "$root" archive "$revision" .agents/skills/godot-game-development \
        tools/install-godot.py tools/godot-release.json tools/build-web.sh | tar -xf - -C "$stage"
    if [[ "$variant" == example ]]; then
        git -C "$root" archive "$revision:templates/godot-relay" | tar -xf - -C "$stage"
    elif [[ "$variant" == pixel ]]; then
        pixel_skill=.agents/skills/godot-pixel-harness
        git -C "$root" archive "$revision:templates/godot-pixel" | tar -xf - -C "$stage"
        git -C "$root" archive "$revision" "$pixel_skill" | tar -xf - -C "$stage"
        pixel_skill_version=$(<"$stage/$pixel_skill/VERSION")
    fi
    sed -i "s/^config\/name=.*/config\/name=\"$game_name\"/" "$stage/project.godot"
else
    if [[ "$variant" == starter ]]; then
        phaser_files=(phaser4/.nvmrc phaser4/.gitignore phaser4/tsconfig.json phaser4/vite.config.ts)
        for skill in $(git -C "$root" ls-tree --name-only "$revision:phaser4/.agents/skills"); do
            [[ "$skill" == gamedev-* ]] || phaser_files+=("phaser4/.agents/skills/$skill")
        done
        git -C "$root" archive "$revision" "${phaser_files[@]}" | tar -xf - -C "$stage" --strip-components=1
    fi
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

python3 - "$stage" "$revision" "$skill_version" "$pixel_skill_version" <<'PY'
from pathlib import Path
import json
import sys

project, revision, ui, pixel = sys.argv[1:]
skills = {"game-ui-composition": ui}
if pixel:
    skills["godot-pixel-harness"] = pixel
lock = {"gamedev_commit": revision, "skills": skills}
(Path(project) / ".agents/skills-lock.json").write_text(json.dumps(lock, indent=2) + "\n")
PY

mv -nT -- "$stage" "$destination"
if [[ -d "$stage" ]]; then
    printf 'Project already exists at %s\n' "$destination" >&2
    exit 1
fi
printf '%s\n' "$destination"
