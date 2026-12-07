SHELL := /bin/sh
PYTHON := .venv/bin/python
GODOT ?= $(shell python3 tools/install-godot.py --target editor)

.PHONY: setup guard import art art-check test capture visual visual-update preview-motion build smoke verify web
setup:
	uv sync --locked
	python3 tools/install-godot.py --target desktop
	$(PYTHON) tools/art.py install

guard:
	test -n "$(GODOT)"
	test "$$("$(GODOT)" --version)" = "$$(python3 -c 'import json; print(json.load(open("tools/godot-release.json"))["build"])')"

import: guard
	mkdir -p build
	touch build/.gdignore
	"$(GODOT)" --headless --editor --import --path .

art:
	$(PYTHON) tools/art.py write

art-check:
	$(PYTHON) tools/art.py check

test: import
	timeout 20 "$(GODOT)" --headless --path . res://main.tscn -- --harness-smoke

capture: import
	LIBGL_ALWAYS_SOFTWARE=1 timeout 45 xvfb-run -a -s "-screen 0 1440x900x24" \
		"$(GODOT)" --display-driver x11 --audio-driver Dummy --disable-vsync --path . --script tests/capture.gd

visual: capture
	$(PYTHON) tools/visual.py

visual-update: capture
	$(PYTHON) tools/visual.py --update

preview-motion: import
	command -v ffmpeg
	mkdir -p build/evidence
	recording=$$(mktemp -d "$(CURDIR)/build/motion.XXXXXX") && \
	trap 'rm -rf -- "$$recording"' 0 && \
	LIBGL_ALWAYS_SOFTWARE=1 timeout 45 xvfb-run -a -s "-screen 0 1200x720x24" \
		"$(GODOT)" --display-driver x11 --audio-driver Dummy --disable-vsync --fixed-fps 60 --path . \
		--write-movie "$$recording/strike.png" --script tests/capture.gd -- --motion-preview && \
	ffmpeg -y -loglevel error -framerate 60 -i "$$recording/strike%08d.png" -i "$$recording/strike.wav" \
		-vf scale=960:540:flags=neighbor -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a aac \
		-movflags +faststart -shortest build/evidence/strike-review.mp4

build: import
	python3 tools/install-godot.py --target desktop
	mkdir -p build/windows build/linux
	"$(GODOT)" --headless --path . --export-release Windows build/windows/game.exe
	"$(GODOT)" --headless --path . --export-release Linux build/linux/game.x86_64

smoke: build
	timeout 20 build/linux/game.x86_64 --headless -- --harness-smoke

verify: art-check test visual smoke

web:
	bash tools/build-web.sh
