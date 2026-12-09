#!/usr/bin/env bash
set -euo pipefail

if (( $# > 3 )); then
    echo "Usage: $0 [scenario.json [output-directory [res://scene.tscn]]]" >&2
    exit 2
fi

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
STITCHER="$PROJECT_DIR/../../core/validators/stitch_contact_sheet.py"
scene_args=()
display_args=()
if (( $# == 0 )); then
    scene_args+=(--harness-scene=res://tests/scenarios/sensory_smoke.tscn)
    display_args+=(--resolution 640x360)
elif (( $# == 3 )); then
    scene_args+=("--harness-scene=$3")
fi
scenario="$(realpath -- "${1:-$PROJECT_DIR/tests/scenarios/smoke_sensory.json}")"
if (( $# >= 2 )); then
    mkdir -p -- "$2"
    out="$(realpath -- "$2")"
else
    mkdir -p -- "$PROJECT_DIR/build/sensory-playtest"
    out="$(mktemp -d "$PROJECT_DIR/build/sensory-playtest/run.XXXXXXXX")"
fi
printf 'Sensory playtest output: %s\n' "$out"

# Leave startup time for scenarios longer than the default watchdog.
quit_after="$(python3 - "$scenario" <<'PY'
import json
import sys

try:
    with open(sys.argv[1], encoding="utf-8") as scenario:
        frames = json.load(scenario).get("max_frames", 180)
    print(max(300, int(frames) + 60))
except (AttributeError, OSError, TypeError, ValueError, OverflowError):
    print(300)
PY
)"

XDG_DATA_HOME="$out/.godot-data" XDG_CACHE_HOME="$out/.godot-cache" \
    LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a -s "-screen 0 1280x720x24" "${GODOT_BIN:-godot}" \
    --path "$PROJECT_DIR" --rendering-method gl_compatibility --rendering-driver opengl3 \
    --audio-driver Dummy --fixed-fps 60 --debug-collisions --quit-after "$quit_after" \
    "${display_args[@]}" --script res://tests/harness_entry.gd -- \
    "--harness-scenario=$scenario" "--harness-out=$out" "${scene_args[@]}"

python3 "$STITCHER" --frames-dir "$out" --meta "$out/frames_meta.json" \
    --out "$out/contact_sheet.png"
