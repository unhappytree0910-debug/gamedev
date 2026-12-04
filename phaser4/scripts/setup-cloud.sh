#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

npm ci --no-audit --no-fund
if [[ -r /etc/apt/sources.list.d/caas-snapshot.list && "$(dpkg --print-architecture)" == amd64 ]]; then
  bash scripts/install-webkit-cloud.sh
fi
if [[ -e .tooling/webkit/usr/lib/x86_64-linux-gnu/libGLESv2.so.2 ]]; then
  # The stock installer checks system libraries and does not see the local WPE bundle.
  PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=1 npx --no-install playwright install chromium firefox webkit
else
  npx --no-install playwright install chromium firefox webkit
fi
npm run assets:check
if [[ "${1:-}" == "--editors" ]]; then
  npm run tools:install
  npm run phaser:examples
fi
