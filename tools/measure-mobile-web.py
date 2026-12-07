#!/usr/bin/env python3
"""Measure the harness smoke builds in a repeatable mobile-browser profile."""

import argparse
from contextlib import nullcontext
from datetime import datetime, timezone
import json
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter

from playwright.sync_api import expect, sync_playwright
from web_test import (
    CHROMIUM_ARGS, GODOT_ACTIVE, GODOT_READY, canvas_layout, chromium_executable,
    godot_canvas, serve_web, wait_for_canvas_color,
)


MOBILE_VIEWPORT = {"width": 390, "height": 844}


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


def measure_godot(page, url, seconds, screenshot):
    started = perf_counter()
    canvas = godot_canvas(page, url)
    wait_for_canvas_color(canvas, GODOT_READY)
    before_input = perf_counter()
    canvas.tap()
    wait_for_canvas_color(canvas, GODOT_ACTIVE)
    metrics = first_action_metrics(page, started, before_input)
    layout = canvas_layout(page, canvas)
    if screenshot:
        page.screenshot(path=screenshot)

    start_frame_sample(page, seconds)
    canvas.tap()
    wait_for_canvas_color(canvas, GODOT_READY)
    return metrics, page.evaluate("() => window.gamedevFrameSample"), layout


def measure_phaser(page, url, seconds, screenshot):
    started = perf_counter()
    response = page.goto(f"{url}?renderer=canvas", wait_until="domcontentloaded", timeout=30000)
    assert response and response.ok, "Could not load the Phaser Web build"
    status = page.get_by_role("status")
    expect(status).to_have_text("게임 준비 완료", timeout=25000)
    canvas = page.locator("#game canvas")
    before_input = perf_counter()
    canvas.tap()
    expect(status).to_have_text("입력 확인")
    metrics = first_action_metrics(page, started, before_input)
    layout = canvas_layout(page, canvas)
    if screenshot:
        page.screenshot(path=screenshot)

    start_frame_sample(page, seconds)
    canvas.tap()
    expect(status).to_have_text("게임 준비 완료")
    return metrics, page.evaluate("() => window.gamedevFrameSample"), layout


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
        play = measure_godot if engine == "godot" else measure_phaser
        if screenshot:
            screenshot.parent.mkdir(parents=True, exist_ok=True)
        metrics, frames, layout = play(page, url, seconds, screenshot)
        assert not errors, errors
    assert frames, "No animation-frame intervals were recorded"
    p95 = sorted(frames)[ceil(0.95 * len(frames)) - 1]
    return {
        **metrics,
        "frame_samples": len(frames),
        "frame_gap_p95_ms": round(p95, 1),
        "frames_over_50_ms": sum(frame > 50 for frame in frames),
        "layout": layout,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=("godot", "phaser4"))
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--web-dir", type=Path)
    target.add_argument("--url", help="The root URL of the exported smoke build, without a query string.")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--sample-seconds", type=int, choices=range(1, 6), default=3)
    parser.add_argument("--chromium", default=chromium_executable())
    parser.add_argument("--output", type=Path)
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--budget", type=Path, help="Optional JSON file with median limits per engine")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")

    limits = {}
    if args.budget:
        limits = json.loads(args.budget.read_text())[args.engine]
        required = {"first_action_ms", "frame_gap_p95_ms", "transfer_bytes_to_first_action"}
        if set(limits) != required or any(type(value) not in (int, float) or not 0 < value < float("inf")
                                          for value in limits.values()):
            parser.error(f"Budget must contain positive finite limits for {', '.join(sorted(required))}")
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
            "build": "smoke",
            "browser": f"Chromium {browser.version}",
            "renderer": "WebGL2 / SwiftShader" if args.engine == "godot" else "Canvas 2D",
            "transport": "uncompressed loopback HTTP" if args.web_dir else "provided HTTP URL",
            "profile": {**MOBILE_VIEWPORT, "dpr": 1, "touch": True, "network_throttling": False},
            "frame_sample_seconds": args.sample_seconds,
            "completed_input_checks": len(runs),
            "median": {key: median(run[key] for run in runs) for key in runs[0] if key != "layout"},
            "runs": runs,
        }
    if limits:
        exceeded = {key: report["median"][key] for key, limit in limits.items()
                    if report["median"][key] > limit}
        report["budget"] = {"limits": limits, "exceeded": exceeded, "passed": not exceeded}
    output = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output + "\n", encoding="utf-8")
    if limits:
        print(f"{args.engine} Web quality budget: {'FAIL' if exceeded else 'PASS'}")
        for key, limit in limits.items():
            print(f"  {key}: {report['median'][key]} / {limit}")
        if exceeded:
            raise SystemExit(1)
    else:
        print(output)


if __name__ == "__main__":
    main()
