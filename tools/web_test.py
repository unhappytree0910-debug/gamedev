"""Serve an exported game on loopback for repeatable browser checks."""

from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import os
from pathlib import Path
import shutil
from threading import Thread
from time import monotonic

from PIL import Image
from playwright.sync_api import expect


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, _format, *args):
        pass


@contextmanager
def serve_web(directory):
    directory = Path(directory).resolve()
    if not (directory / "index.html").is_file():
        raise FileNotFoundError(f"No Web export at {directory / 'index.html'}")
    handler = partial(QuietHandler, directory=str(directory))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()
            worker.join()


def chromium_executable():
    return os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE") or shutil.which("chromium")


GODOT_READY = (32, 50, 72)
GODOT_ACTIVE = (49, 85, 69)


def godot_canvas(page, url):
    response = page.goto(url, wait_until="domcontentloaded", timeout=30000)
    assert response and response.ok, "Could not load the Godot Web export"
    page.locator("#status").wait_for(state="detached", timeout=30000)
    canvas = page.locator("canvas")
    expect(canvas).to_be_visible()
    return canvas


def canvas_layout(page, canvas):
    """Check that the game canvas fits in the current visible layout viewport."""
    layout = page.evaluate("""() => ({
        width: innerWidth,
        height: innerHeight,
        scroll_width: document.documentElement.scrollWidth,
    })""")
    bounds = canvas.bounding_box()
    assert bounds and bounds["width"] > 0 and bounds["height"] > 0, "Missing canvas bounds"
    assert layout["scroll_width"] <= layout["width"], f"Horizontal overflow: {layout}"
    assert bounds["x"] >= -1 and bounds["y"] >= -1, f"Canvas starts outside the viewport: {bounds}"
    assert bounds["x"] + bounds["width"] <= layout["width"] + 1, f"Canvas exceeds viewport width: {bounds}"
    assert bounds["y"] + bounds["height"] <= layout["height"] + 1, f"Canvas exceeds viewport height: {bounds}"
    return {"viewport": layout, "canvas": bounds}


def wait_for_canvas_color(canvas, expected):
    deadline = monotonic() + 5
    actual = None
    while monotonic() < deadline:
        with Image.open(BytesIO(canvas.screenshot(timeout=5000))) as image:
            actual = image.convert("RGB").getpixel((8, 8))
        if max(abs(a - b) for a, b in zip(actual, expected)) <= 2:
            return
    raise AssertionError(f"Canvas at (8, 8) drew {actual}, expected {expected}")


CHROMIUM_ARGS = [
    "--disable-dev-shm-usage",
    "--enable-unsafe-swiftshader",
    "--use-gl=angle",
    "--use-angle=swiftshader",
]
