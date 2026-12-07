#!/usr/bin/env bash
set -euo pipefail

source_image="${1:-evidence/generated/godot-web/desktop.png}"
output="${2:-evidence/generated/diagnostics}"
mkdir -p "$output"
magick "$source_image" -colorspace Gray "$output/grayscale.png"
magick "$source_image" -blur 0x10 "$output/blur.png"
magick "$source_image" -resize 33% "$output/thumbnail.png"
