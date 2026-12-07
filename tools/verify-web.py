#!/usr/bin/env python3
"""Verify a Godot Web smoke scene at desktop and mobile viewports."""

import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from web_test import (
    CHROMIUM_ARGS, GODOT_ACTIVE, GODOT_READY, canvas_layout, chromium_executable,
    godot_canvas, serve_web, wait_for_canvas_color,
)


def verify(browser, url, width, height, touch, screenshot):
    with browser.new_context(
        viewport={"width": width, "height": height},
        has_touch=touch,
        is_mobile=touch,
        device_scale_factor=1,
    ) as context:
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        try:
            canvas = godot_canvas(page, url)
            wait_for_canvas_color(canvas, GODOT_READY)
            ready = canvas_layout(page, canvas)
            if touch:
                canvas.tap()
            else:
                canvas.click()
            wait_for_canvas_color(canvas, GODOT_ACTIVE)
            active = canvas_layout(page, canvas)
            page.screenshot(path=screenshot.with_name(f"{screenshot.stem}-active.png"))
            if touch:
                canvas.tap()
            else:
                page.keyboard.press("Space")
            wait_for_canvas_color(canvas, GODOT_READY)
            restored = canvas_layout(page, canvas)
            assert not errors, errors
            return {"ready": ready, "active": active, "restored": restored}
        finally:
            page.screenshot(path=screenshot)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--web-dir", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=Path("evidence/generated/godot-web"))
    parser.add_argument("--chromium", default=chromium_executable())
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    results = {}
    with serve_web(args.web_dir) as url, sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chromium, args=CHROMIUM_ARGS)
        for name, width, height, touch in (
            ("desktop", 1440, 900, False),
            ("tablet", 1024, 768, True),
            ("mobile", 390, 844, True),
            ("compact", 320, 667, True),
        ):
            results[name] = verify(browser, url, width, height, touch, args.output / f"{name}.png")
    (args.output / "layout.json").write_text(json.dumps(results, indent=2) + "\n")
    print("Godot Web smoke: PASS (desktop keyboard, mobile touch, four viewports)")


if __name__ == "__main__":
    main()
