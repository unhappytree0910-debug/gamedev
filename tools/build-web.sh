#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
engine="${AFTERLIGHT_GODOT:-$(python3 tools/install-godot.py)}"
mkdir -p build/web
: > build/.gdignore
"$engine" --headless --editor --import --path .
"$engine" --headless --path . --export-release Web build/web/index.html
shopt -s nullglob
licenses=(assets/fonts/licenses/*-OFL.txt)
if (( ${#licenses[@]} )); then
    mkdir -p build/web/licenses
    cp -- "${licenses[@]}" build/web/licenses/
fi
