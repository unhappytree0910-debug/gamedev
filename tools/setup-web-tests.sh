#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
if (( $# > 1 )) || [[ "${1:-}" != "" && "$1" != --with-deps ]]; then
    printf 'Usage: %s [--with-deps]\n' "$0" >&2
    exit 2
fi

mkdir -p build
touch build/.gdignore
venv="$PWD/build/web-tests-venv"
if [[ ! -x "$venv/bin/python" ]]; then
    python3 -m venv "$venv"
fi
python="$venv/bin/python"
"$python" -m pip install -q --disable-pip-version-check -r tools/web-test-requirements.txt >&2
if [[ "${1:-}" == --with-deps ]]; then
    "$python" -m playwright install --with-deps chromium >&2
elif [[ -z "${PLAYWRIGHT_CHROMIUM_EXECUTABLE:-}" ]] && ! command -v chromium >/dev/null; then
    "$python" -m playwright install chromium >&2
fi
printf '%s\n' "$python"
