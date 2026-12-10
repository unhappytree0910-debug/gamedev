#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if (( $# > 1 )) || [[ "${1:-}" != "" && "$1" != --editors && "$1" != --verify ]]; then
  printf 'Usage: %s [--editors|--verify]\n' "$0" >&2
  exit 2
fi

if command -v flock >/dev/null; then
  mkdir -p .tooling
  exec 9>.tooling/cloud-setup.lock
  flock 9
fi

dependency_stamp=node_modules/.gamedev-setup
node_version=$(node --version)
manifest_hashes=$(sha256sum package.json package-lock.json)
dependency_key="$node_version $manifest_hashes"
if [[ ! -x node_modules/.bin/playwright || ! -f node_modules/.package-lock.json || ! -f "$dependency_stamp" ]] ||
   [[ "$(<"$dependency_stamp")" != "$dependency_key" ]]; then
  npm ci --no-audit --no-fund
  printf '%s\n' "$dependency_key" > "$dependency_stamp"
fi

webkit_libs=.tooling/webkit/usr/lib/x86_64-linux-gnu
if [[ ! -e "$webkit_libs/libGLESv2.so.2" || ! -e "$webkit_libs/libgtk-4.so.1" ]] &&
   [[ -r /etc/apt/sources.list.d/caas-snapshot.list && "$(dpkg --print-architecture)" == amd64 ]]; then
  bash scripts/install-webkit-cloud.sh
fi

missing_browser_executables() {
  # Use the pinned Playwright installer's registry for its cache paths, headless shell, and FFmpeg.
  node --input-type=module - <<'JS'
import { accessSync, constants, statSync } from 'node:fs';
import { registry } from 'playwright-core/lib/coreBundle';

const missing = [];
for (const browser of registry.registry.resolveBrowsers(['chromium', 'firefox', 'webkit'], {})) {
  try {
    const path = browser.executablePath();
    accessSync(path, constants.X_OK);
    if (!statSync(path).isFile()) missing.push(browser.name);
  } catch {
    missing.push(browser.name);
  }
}
console.log(missing.join(' '));
JS
}

install_browsers() {
  if [[ -e "$webkit_libs/libGLESv2.so.2" && -e "$webkit_libs/libgtk-4.so.1" ]]; then
    # The stock installer checks system libraries and does not see the local WPE bundle.
    PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1 node_modules/.bin/playwright install "$@"
  else
    node_modules/.bin/playwright install "$@"
  fi
}

missing_browsers=$(missing_browser_executables)
if [[ -n "$missing_browsers" ]]; then
  read -r -a browsers <<< "$missing_browsers"
  install_browsers "${browsers[@]}"
  missing_browsers=$(missing_browser_executables)
  if [[ -n "$missing_browsers" ]]; then
    # A stale INSTALLATION_COMPLETE marker can make a regular install skip a damaged cache entry.
    read -r -a browsers <<< "$missing_browsers"
    install_browsers --force "${browsers[@]}"
    missing_browsers=$(missing_browser_executables)
    if [[ -n "$missing_browsers" ]]; then
      printf 'Missing Playwright executables after repair: %s\n' "$missing_browsers" >&2
      exit 1
    fi
  fi
fi

if [[ "${1:-}" == --verify ]]; then
  npm run verify
  exit
fi

npm run assets:check
if [[ "${1:-}" == "--editors" ]]; then
  npm run tools:install
  npm run phaser:examples
fi
