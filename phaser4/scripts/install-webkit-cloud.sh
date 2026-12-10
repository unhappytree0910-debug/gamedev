#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

cloud_sources=/etc/apt/sources.list.d/caas-snapshot.list
cloud_target="$PWD/.tooling/webkit"
cloud_libs="$cloud_target/usr/lib/x86_64-linux-gnu"
if [[ -e "$cloud_libs/libGLESv2.so.2" && -e "$cloud_libs/libgtk-4.so.1" ]]; then
  printf '%s\n' 'Cloud WebKit libraries are already present.'
  exit 0
fi
if [[ "$(dpkg --print-architecture)" != amd64 || ! -r "$cloud_sources" ]]; then
  printf '%s\n' 'This installer requires an x86-64 Codex Cloud Debian snapshot.' >&2
  exit 1
fi

mkdir -p .tooling
scratch=$(mktemp -d "$PWD/.tooling/webkit-debs.XXXXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
mkdir -p "$scratch"/{lists/partial,cache/archives/partial,empty-conf,empty-sources,extracted}
cp "$cloud_sources" "$scratch/sources.list"
cat > "$scratch/apt.conf" <<CONFIG
Dir::Etc::Parts "$scratch/empty-conf";
Dir::Etc::sourcelist "$scratch/sources.list";
Dir::Etc::sourceparts "$scratch/empty-sources";
Dir::State::lists "$scratch/lists";
Dir::Cache "$scratch/cache";
Debug::NoLocking "true";
Acquire::Languages "none";
CONFIG
export APT_CONFIG="$scratch/apt.conf"
apt-get update -q
apt-get install --download-only --no-install-recommends -y \
  libgtk-4-1 libgraphene-1.0-0 libharfbuzz-icu0 libmanette-0.2-0 libhyphen0 libgles2

for archive in "$scratch"/cache/archives/*.deb; do
  dpkg-deb -x "$archive" "$scratch/extracted"
done
mkdir -p "$cloud_target"
cp -a "$scratch/extracted/." "$cloud_target/"
