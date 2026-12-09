#!/usr/bin/env bash
set -euo pipefail

template_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export NODE_PATH="${NODE_PATH:+${NODE_PATH}:}/opt/harness-node/node_modules"
export PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-/opt/pw-browsers}"

npm --prefix "$template_dir" run build
exec node "$template_dir/scripts/run_sensory_playtest.mjs" "$@"
