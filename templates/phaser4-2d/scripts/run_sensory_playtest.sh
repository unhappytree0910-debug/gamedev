#!/usr/bin/env bash
set -euo pipefail

template_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
(cd "$template_dir" && npm exec -- vite build --mode sensory)
exec node "$template_dir/scripts/run_sensory_playtest.mjs" "$@"
