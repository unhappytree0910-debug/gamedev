#!/usr/bin/env python3
"""Play the example builds and record a repeatable Cloud mobile-browser baseline."""

import argparse
from contextlib import nullcontext
from datetime import datetime, timezone
from io import BytesIO
import json
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter

from PIL import Image, ImageChops
from playwright.sync_api import expect, sync_playwright
from web_test import CHROMIUM_ARGS, chromium_executable, serve_web


MOBILE_VIEWPORT = {"width": 390, "height": 844}
RELAY_READY = (93, 175, 229)
RELAY_ACTIVE = (118, 218, 195)
RELAY_COMPLETE = (137, 229, 138)
RELAY_FAILED = (255, 141, 120)
RELAY_START = (84, 202, 231)
RELAY_SIGNAL = (255, 216, 115)
RELAY_COLUMNS = (86, 195, 304)


def color_center(image, color):
    difference = ImageChops.difference(image, Image.new("RGB", image.size, color))
    red, green, blue = difference.split()
    largest = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    box = largest.point(lambda value: 255 if value <= 2 else 0).getbbox()
    if box:
        left, top, right, bottom = box
        return (left + right) // 2, (top + bottom) // 2
    return None


def wait_for_color(page, color, point=None):
    expires = perf_counter() + 5
    while perf_counter() < expires:
        image = Image.open(BytesIO(page.screenshot(timeout=5000))).convert("RGB")
        if point is None:
            center = color_center(image, color)
            if center is not None:
                return center
        elif max(abs(a - b) for a, b in zip(image.getpixel(point), color)) <= 2:
            return point
    raise AssertionError(f"Signal Relay never drew {color} at {point}")


def tap_relay_pad(page, column, y):
    x = RELAY_COLUMNS[column]
    wait_for_color(page, RELAY_SIGNAL, (x - 14, y - 20))
    page.touchscreen.tap(x, y)


def start_frame_sample(page, seconds):
    page.evaluate("""seconds => {
        window.gamedevFrameSample = new Promise(resolve => {
            const gaps = [];
            let previous;
            const end = performance.now() + 1000 * seconds;
            function tick(now) {
                if (previous !== undefined) gaps.push(now - previous);
                if (now < end) {
                    previous = now;
                    requestAnimationFrame(tick);
                } else {
                    resolve(gaps);
                }
            }
            requestAnimationFrame(tick);
        });
    }""", seconds)


def first_action_metrics(page, started, before_input):
    accepted = perf_counter()
    transfer_bytes = page.evaluate("""() => {
        const entries = performance.getEntriesByType("navigation")
            .concat(performance.getEntriesByType("resource"));
        return entries.reduce((total, entry) => total + entry.transferSize, 0);
    }""")
    return {
        "first_action_ms": round((accepted - started) * 1000, 1),
        "input_observation_ms": round((accepted - before_input) * 1000, 1),
        "transfer_bytes_to_first_action": transfer_bytes,
    }


def verify_relay(page, url, seconds):
    started = perf_counter()
    response = page.goto(url, wait_until="domcontentloaded", timeout=30000)
    assert response and response.ok, "Could not load the Godot Web export"
    page.locator("#status").wait_for(state="detached", timeout=30000)
    expect(page.locator("canvas")).to_be_visible()
    indicator = wait_for_color(page, RELAY_READY)
    start_position = wait_for_color(page, RELAY_START)
    before_input = perf_counter()
    page.touchscreen.tap(*start_position)
    wait_for_color(page, RELAY_ACTIVE, indicator)
    metrics = first_action_metrics(page, started, before_input)

    start_frame_sample(page, seconds)
    _, pad_y = wait_for_color(page, RELAY_SIGNAL)
    tap_relay_pad(page, 1, pad_y)
    tap_relay_pad(page, 0, pad_y)
    frames = page.evaluate("() => window.gamedevFrameSample")

    for number in (3, 2, 3):
        x = RELAY_COLUMNS[number - 1]
        wait_for_color(page, RELAY_SIGNAL, (x - 14, pad_y - 20))
        page.keyboard.press(str(number))
    wait_for_color(page, RELAY_COMPLETE, indicator)

    page.touchscreen.tap(*start_position)
    wait_for_color(page, RELAY_ACTIVE, indicator)
    page.touchscreen.tap(RELAY_COLUMNS[0], pad_y)
    wait_for_color(page, RELAY_FAILED, indicator)
    page.keyboard.press("Enter")
    wait_for_color(page, RELAY_ACTIVE, indicator)
    return metrics, frames


def verify_relic_hunt(page, url, seconds):
    started = perf_counter()
    response = page.goto(f"{url}?renderer=canvas", wait_until="domcontentloaded", timeout=30000)
    assert response and response.ok, "Could not load the Phaser Web build"
    start = page.get_by_role("button", name="시작", exact=True)
    expect(start).to_be_enabled(timeout=25000)
    expect(page.locator("canvas")).to_be_visible()
    before_input = perf_counter()
    start.tap()
    status = page.get_by_role("status")
    expect(status).to_have_text("푸른 유물을 모두 모으세요.")
    metrics = first_action_metrics(page, started, before_input)

    start_frame_sample(page, seconds)
    right = page.get_by_role("button", name="오른쪽으로 이동")
    up = page.get_by_role("button", name="위로 이동")
    down = page.get_by_role("button", name="아래로 이동")
    right.tap()
    right.tap()
    expect(page.locator("#score")).to_have_text("1 / 3")
    frames = page.evaluate("() => window.gamedevFrameSample")

    for button in (up, up, right, right, down, right, right, down, down):
        button.tap()
    expect(status).to_have_text("유물을 모두 모았습니다.")
    page.get_by_role("button", name="다시 시작").tap()
    expect(page.locator("#score")).to_have_text("0 / 3")
    return metrics, frames


def measure(browser, url, engine, seconds, screenshot):
    with browser.new_context(
        viewport=MOBILE_VIEWPORT,
        device_scale_factor=1,
        has_touch=True,
        is_mobile=True,
        reduced_motion="reduce",
        service_workers="block",
    ) as context:
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
        play = verify_relay if engine == "godot" else verify_relic_hunt
        metrics, frames = play(page, url, seconds)
        assert not errors, errors
        if screenshot:
            screenshot.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=screenshot)
    assert frames, "No animation-frame intervals were recorded"
    p95 = sorted(frames)[ceil(0.95 * len(frames)) - 1]
    return {
        **metrics,
        "frame_samples": len(frames),
        "frame_gap_p95_ms": round(p95, 1),
        "frames_over_50_ms": sum(frame > 50 for frame in frames),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=("godot", "phaser4"))
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--web-dir", type=Path)
    target.add_argument("--url", help="The root URL of the exported example, without a query string.")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--sample-seconds", type=int, choices=range(1, 6), default=3)
    parser.add_argument("--chromium", default=chromium_executable())
    parser.add_argument("--output", type=Path, help="Save detailed JSON and print a short summary.")
    parser.add_argument("--screenshot", type=Path)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")

    url_context = serve_web(args.web_dir) if args.web_dir else nullcontext(args.url)
    with url_context as url, sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chromium, args=CHROMIUM_ARGS)
        runs = [
            measure(browser, url, args.engine, args.sample_seconds, args.screenshot if run == 0 else None)
            for run in range(args.runs)
        ]
        report = {
            "measured_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "engine": args.engine,
            "build": "Signal Relay" if args.engine == "godot" else "Relic Hunt",
            "browser": f"Chromium {browser.version}",
            "renderer": "WebGL2 / SwiftShader" if args.engine == "godot" else "Canvas 2D",
            "transport": "uncompressed loopback HTTP" if args.web_dir else "provided HTTP URL",
            "profile": {**MOBILE_VIEWPORT, "dpr": 1, "touch": True, "network_throttling": False},
            "frame_sample_seconds": args.sample_seconds,
            "completed_and_restarted_rounds": len(runs),
            "median": {key: median(run[key] for run in runs) for key in runs[0]},
            "runs": runs,
        }
    output = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output + "\n", encoding="utf-8")
        metrics = report["median"]
        print(f"Saved benchmark JSON to {args.output}")
        print(
            f"{report['build']} ({args.runs} runs), median first action {metrics['first_action_ms']:.1f} ms, "
            f"transfer {metrics['transfer_bytes_to_first_action'] / 1024**2:.2f} MiB, "
            f"frame gap p95 {metrics['frame_gap_p95_ms']:.1f} ms, "
            f"frames over 50 ms {metrics['frames_over_50_ms']:g}, "
            f"completed and restarted {report['completed_and_restarted_rounds']}/{args.runs}"
        )
    else:
        print(output)


if __name__ == "__main__":
    main()
