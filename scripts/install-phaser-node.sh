#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
project=${1:-$root/templates/phaser4-2d}
version=$(<"$project/.nvmrc")
if [[ ! "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    printf 'Expected an exact Node version in %s/.nvmrc\n' "$project" >&2
    exit 1
fi

if command -v node >/dev/null && command -v npm >/dev/null && [[ "$(node --version)" == "v$version" ]]; then
    dirname "$(command -v node)"
    exit 0
fi

cache="${XDG_DATA_HOME:-$HOME/.local/share}/gamedev/node"
release="node-v${version}-linux-x64"
archive="$release.tar.xz"
if [[ -x "$cache/$release/bin/node" && -x "$cache/$release/bin/npm" ]] &&
    [[ "$("$cache/$release/bin/node" --version)" == "v$version" ]]; then
    printf '%s\n' "$cache/$release/bin"
    exit 0
fi

if [[ "$(uname -s)" != Linux || "$(uname -m)" != x86_64 ]]; then
    printf 'Add Node %s for this platform to PATH.\n' "$version" >&2
    exit 1
fi
if ! awk -v file="$archive" '$2 == file { found = 1 } END { exit !found }' "$root/scripts/node-archives.sha256"; then
    printf 'Missing official checksum for %s in scripts/node-archives.sha256.\n' "$archive" >&2
    exit 1
fi

mkdir -p "$cache"
stage=$(mktemp -d "$cache/.node-XXXXXX")
trap 'rm -rf -- "$stage"' EXIT
cd "$stage"
printf 'Downloading Node %s\n' "$version" >&2
curl --fail --silent --show-error --location --max-time 120 \
    --output "$archive" "https://nodejs.org/dist/v$version/$archive"
sha256sum --check --ignore-missing "$root/scripts/node-archives.sha256" >&2
tar -xJf "$archive"
mv -nT -- "$release" "$cache/$release"
if [[ "$("$cache/$release/bin/node" --version)" != "v$version" ]]; then
    printf 'Node cache does not contain the pinned version at %s.\n' "$cache/$release" >&2
    exit 1
fi
printf '%s\n' "$cache/$release/bin"
