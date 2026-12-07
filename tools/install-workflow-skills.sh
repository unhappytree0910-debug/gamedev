#!/usr/bin/env bash
set -euo pipefail

bundle=$(cd "$(dirname "${BASH_SOURCE[0]}")/workflow-skills" && pwd)
destination="${1:-$HOME/.agents/skills}"
skills=(grill-me to-prd handoff)

if (( $# > 1 )); then
    printf 'Usage: %s [skills-directory]\n' "$0" >&2
    exit 2
fi

mkdir -p -- "$destination"
stage=$(mktemp -d "$destination/.workflow-skills-XXXXXX")
trap 'rm -rf -- "$stage"' EXIT
for skill in "${skills[@]}"; do
    cp -R -- "$bundle/$skill" "$stage/$skill"
    cp -- "$bundle/LICENSE" "$stage/$skill/LICENSE"
    installed="$destination/$skill"
    if [[ -e "$installed" || -L "$installed" ]] && ! diff -qr -- "$stage/$skill" "$installed"; then
        printf 'Existing skill differs at %s. Preserved the existing installation.\n' "$installed" >&2
        exit 1
    fi
done

for skill in "${skills[@]}"; do
    mv -nT -- "$stage/$skill" "$destination/$skill"
    if [[ -d "$stage/$skill" ]]; then
        diff -qr -- "$stage/$skill" "$destination/$skill"
    fi
    printf '%s\n' "$destination/$skill/SKILL.md"
done
