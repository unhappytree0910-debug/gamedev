#!/usr/bin/env python3
import argparse
from contextlib import nullcontext
from io import BytesIO
from pathlib import Path
from statistics import median
from time import perf_counter

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright
from web_test import CHROMIUM_ARGS, chromium_executable, serve_web


ACCENT = (248, 196, 126)
INK = (16, 21, 19)
HERO_SAMPLE = (905, 185, 1175, 324)


def snapshot(page, directory, name):
    image = Image.open(BytesIO(page.screenshot(path=directory / f"{name}.png"))).convert("RGB")
    assert image.getcolors(64) is None, f"{name}: expected a rendered UI"
    return image


def mean(image, region):
    return ImageStat.Stat(image.crop(region)).mean


def moved_enough(before, after, region, minimum=4):
    difference = ImageChops.difference(before.crop(region), after.crop(region))
    return sum(ImageStat.Stat(difference).mean) / 3 > minimum


def assert_action(image, point):
    pixel = image.getpixel(point)
    assert max(abs(actual - expected) for actual, expected in zip(pixel, ACCENT)) < 7, (point, pixel)


def open_game(browser, url, width, height, touch=False):
    page = browser.new_page(
        viewport={"width": width, "height": height},
        device_scale_factor=1,
        is_mobile=touch,
        has_touch=touch,
        reduced_motion="reduce" if touch else "no-preference",
    )
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
    started = perf_counter()
    response = page.goto(url, timeout=25000)
    assert response and response.ok, "The Web export did not respond"
    page.locator("#status").wait_for(state="detached", timeout=25000)
    startup = perf_counter() - started
    page.wait_for_timeout(500)
    canvas = page.locator("canvas").bounding_box()
    assert canvas and canvas["width"] == width and canvas["height"] == height, canvas
    return page, errors, startup


def verify_desktop(browser, url, directory):
    page, errors, startup = open_game(browser, url, 1440, 900)
    original = snapshot(page, directory, "desktop")
    assert_action(original, (1170, 758))
    frame_gaps = page.evaluate("""async () => {
        let previous = await new Promise(requestAnimationFrame);
        const gaps = [];
        for (let i = 0; i < 25; i++) {
            const now = await new Promise(requestAnimationFrame);
            gaps.push(now - previous);
            previous = now;
        }
        return gaps;
    }""")
    page.keyboard.press("Enter")
    page.wait_for_timeout(500)
    briefing = snapshot(page, directory, "briefing")
    assert sum(mean(briefing, HERO_SAMPLE)) < sum(mean(original, HERO_SAMPLE)) * 0.55
    page.keyboard.press("Escape")
    page.keyboard.press("ArrowDown")
    page.wait_for_timeout(300)
    second = snapshot(page, directory, "glasswater")
    assert moved_enough(original, second, HERO_SAMPLE, 20)
    page.keyboard.press("ArrowDown")
    page.wait_for_timeout(300)
    third = snapshot(page, directory, "obsidian")
    assert moved_enough(second, third, HERO_SAMPLE, 15)
    page.keyboard.press("Enter")
    page.wait_for_timeout(450)
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    page.wait_for_timeout(250)
    queued = snapshot(page, directory, "queued")
    assert_action(queued, (1170, 758))
    assert not moved_enough(third, queued, HERO_SAMPLE), "Queueing must preserve the selected route"
    page.keyboard.press("Enter")
    page.wait_for_timeout(450)
    duplicate = snapshot(page, directory, "duplicate-disabled")
    assert sum(mean(duplicate, HERO_SAMPLE)) < sum(mean(third, HERO_SAMPLE)) * 0.55
    page.keyboard.press("Escape")
    page.mouse.click(394, 37)
    page.wait_for_timeout(250)
    log = snapshot(page, directory, "flight-log")
    assert moved_enough(third, log, HERO_SAMPLE, 15), "Flight Log should replace the route preview"
    page.keyboard.press("Escape")
    page.wait_for_timeout(250)
    returned = snapshot(page, directory, "return")
    assert not moved_enough(third, returned, HERO_SAMPLE)
    assert not errors, errors
    page.close()
    return startup, median(frame_gaps)


def verify_touch(browser, url, directory):
    page, errors, _ = open_game(browser, url, 390, 844, touch=True)
    original = snapshot(page, directory, "compact")
    assert_action(original, (48, 778))
    page.touchscreen.tap(220, 30)
    page.touchscreen.tap(316, 286)
    page.wait_for_timeout(250)
    localized = snapshot(page, directory, "compact-ko")
    assert moved_enough(original, localized, (22, 395, 365, 526), 15), "Touch should select another route"
    page.touchscreen.tap(194, 780)
    page.wait_for_timeout(250)
    briefing = snapshot(page, directory, "compact-briefing-ko")
    assert sum(mean(briefing, (22, 749, 365, 825))) < sum(mean(localized, (22, 749, 365, 825))) * 0.55
    assert not errors, errors
    page.close()


def verify_narrow(browser, url, directory):
    page, errors, _ = open_game(browser, url, 320, 667, touch=True)
    first = snapshot(page, directory, "narrow")
    for y in (30, 280, 450):
        assert first.getpixel((316, y)) == INK, f"Content exceeds the narrow right margin at {y}"
    page.mouse.move(160, 560)
    page.mouse.wheel(0, 485)
    page.wait_for_timeout(350)
    scrolled = snapshot(page, directory, "narrow-scrolled")
    action_rows = [y for y in range(450, 666) if scrolled.getpixel((46, y)) == ACCENT and scrolled.getpixel((267, y)) == ACCENT]
    assert len(action_rows) >= 35, "The action must be reachable by scrolling"
    page.touchscreen.tap(153, action_rows[len(action_rows) // 2])
    page.wait_for_timeout(300)
    dialog = snapshot(page, directory, "narrow-briefing")
    assert moved_enough(scrolled, dialog, (18, 425, 300, 650), 15), "The scrolled action must open the briefing"
    assert not errors, errors
    page.close()


def main():
    parser = argparse.ArgumentParser(description="Capture and verify the exported Afterlight UI in Chromium.")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--url")
    target.add_argument("--web-dir", type=Path)
    parser.add_argument("--output", type=Path, default=Path("evidence/generated"))
    parser.add_argument("--chromium", default=chromium_executable())
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    url_context = serve_web(args.web_dir) if args.web_dir else nullcontext(args.url or "http://127.0.0.1:3000/")
    with url_context as url, sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=args.chromium,
            args=CHROMIUM_ARGS,
        )
        startup, frame_gap = verify_desktop(browser, url, args.output)
        verify_touch(browser, url, args.output)
        page, errors, _ = open_game(browser, url, 1024, 768)
        snapshot(page, args.output, "medium")
        assert not errors, errors
        page.close()
        verify_narrow(browser, url, args.output)
        print("Afterlight Web: PASS (1440×900 keyboard, 390×844 touch, 1024×768 render, 320×667 scroll and touch)")
        print(f"Local startup {startup:.2f}s. Median browser animation-frame interval {frame_gap:.1f}ms (25 samples).")


if __name__ == "__main__":
    main()
