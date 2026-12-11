#!/usr/bin/env python3
"""Measure the rendered pixels of the Godot starter probe in a Web export."""

from io import BytesIO
import sys

from PIL import Image
from playwright.sync_api import sync_playwright
from web_test import CHROMIUM_ARGS, chromium_executable, serve_web


def check_pixels(page):
    image = Image.open(BytesIO(page.screenshot(scale="device"))).convert("RGB")
    zoom = min(image.width // 320, image.height // 180)
    assert zoom >= 1
    bounds = image.getbbox()
    assert bounds, "The pixel probe did not render"
    left, top, right, bottom = bounds
    assert abs(left - ((image.width - 320 * zoom) // 2 + 8 * zoom)) <= 1, bounds
    assert abs(top - ((image.height - 180 * zoom) // 2 + 8 * zoom)) <= 1, bounds

    expected = Image.new("RGB", (12 * zoom, 6 * zoom))
    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255)]
    for sprite_x, sprite_y in [(0, 0), (10, 4)]:
        for index, color in enumerate(colors):
            x = (sprite_x + index % 2) * zoom
            y = (sprite_y + index // 2) * zoom
            expected.paste(color, (x, y, x + zoom, y + zoom))
    assert image.crop((left, top, right, bottom)).tobytes() == expected.tobytes(), (
        f"Expected {zoom}×{zoom} unfiltered, aligned pixel blocks at {image.size}"
    )


with serve_web(sys.argv[1]) as url, sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=chromium_executable(), args=CHROMIUM_ARGS)
    for ratio in (1, 1.25, 2):
        page = browser.new_page(viewport={"width": 393, "height": 739}, device_scale_factor=ratio)
        page.goto(url)
        page.locator("#status").wait_for(state="detached")
        for width, height in ((393, 739), (1107, 653)):
            page.set_viewport_size({"width": width, "height": height})
            page.wait_for_function(
                """() => {
                    const canvas = document.querySelector('canvas');
                    return Math.abs(canvas.width - innerWidth * devicePixelRatio) < 1 &&
                        Math.abs(canvas.height - innerHeight * devicePixelRatio) < 1;
                }"""
            )
            page.evaluate("() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
            check_pixels(page)
        page.close()
    browser.close()
print("Godot pixel art verified at device pixel ratios 1, 1.25 and 2")
