#!/usr/bin/env bash
set -euo pipefail

bundle="${GAMEDEV_WEBKIT_HEADLESS_DIR:?Missing Playwright WebKit WPE bundle}"
export WEBKIT_EXEC_PATH="$bundle/bin"
export WEBKIT_INJECTED_BUNDLE_PATH="$bundle/lib"
export WEBKIT_INSPECTOR_RESOURCES_PATH="$bundle/share"
export WEBKIT_FORCE_COMPLEX_TEXT=1
export LD_LIBRARY_PATH="$bundle/lib:$bundle/sys/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$bundle/bin/MiniBrowser" "$@"
