#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

destination="$PWD/.tooling/references/phaser-examples"
commit=b122c42be8db12a8423f21ca1dd82a96e6a98f59

if [[ -d "$destination/public/src" ]] && [[ "$(git -C "$destination" rev-parse HEAD)" == "$commit" ]]; then
  printf 'Phaser examples: %s\n' "$destination/public/src"
  exit 0
fi
if [[ -e "$destination" ]]; then
  printf 'Existing reference checkout at %s. Move it before restoring the pinned copy.\n' "$destination" >&2
  exit 1
fi

mkdir -p "$(dirname "$destination")"
staging=$(mktemp -d "$(dirname "$destination")/examples.XXXXXXXX")
trap 'rm -rf -- "$staging"' EXIT
git -C "$staging" init --quiet
git -C "$staging" remote add origin https://github.com/phaserjs/examples.git
git -C "$staging" sparse-checkout set public/src
git -C "$staging" fetch --quiet --depth=1 --filter=blob:none origin "$commit"
git -C "$staging" checkout --quiet --detach "$commit"
mv "$staging" "$destination"
printf 'Phaser examples: %s\n' "$destination/public/src"
