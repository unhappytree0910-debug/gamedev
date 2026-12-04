#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
engine="${AFTERLIGHT_GODOT:-godot}"
mkdir -p build/web/licenses
: > build/.gdignore
"$engine" --headless --editor --import --path .
"$engine" --headless --path . --export-release Web build/web/index.html
cp assets/fonts/licenses/*-OFL.txt build/web/licenses/
