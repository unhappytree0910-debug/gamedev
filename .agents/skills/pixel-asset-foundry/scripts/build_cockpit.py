#!/usr/bin/env python3
"""Embed one verified atlas in an offline curation cockpit."""

import argparse
import base64
import json
from pathlib import Path
import sys

from foundry_paths import slug, within, write_atomic

HTML = """<!doctype html>
<html lang="ko">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,">
<title>픽셀 에셋 검토</title>
<style>
:root { color-scheme: dark; font: 1rem system-ui, sans-serif; }
body { margin: 1.5rem auto; padding: 0 1rem; max-width: 64rem; }
.controls { display: flex; gap: .75rem; flex-wrap: wrap; align-items: center; }
#preview { overflow: auto; padding: 1rem; }
canvas { display: block; image-rendering: pixelated; }
button, select { font: inherit; }
</style>
<h1 id="asset">픽셀 에셋 검토</h1>
<div class="controls">
  <label>애니메이션 <select id="clip"></select></label>
  <button id="back">이전 프레임</button>
  <button id="play" aria-pressed="false">재생</button>
  <button id="next">다음 프레임</button>
  <label>배율 <select id="zoom"><option>2</option><option selected>4</option><option>6</option></select>×</label>
  <label>속도 <select id="speed"><option>0.5</option><option selected>1</option><option>2</option></select>×</label>
  <label>배경 <select id="background"><option value="#252735">어두움</option><option value="#e4e5e8">밝음</option><option value="#647e68">초록</option></select></label>
  <label><input type="checkbox" id="grid"> 셀 경계</label>
  <label><input type="checkbox" id="feet"> 발 기준선</label>
</div>
<p id="status"></p>
<div id="preview"><canvas aria-label="프레임 미리보기"></canvas></div>
<script id="data" type="application/json">__DATA__</script>
<script>
const info = JSON.parse(document.getElementById("data").textContent);
const get = id => document.getElementById(id);
const canvas = document.querySelector("canvas");
const ctx = canvas.getContext("2d");
const sheet = new Image();
const clip = get("clip");
const play = get("play");
const [width, height] = info.cell;
let frame = 0, playing = false, last = 0, animationFrame = 0;

for (const name of Object.keys(info.clips)) clip.add(new Option(name, name));
get("asset").textContent = info.entity;
function current() { return info.clips[clip.value]; }
function draw() {
  if (!sheet.complete || !sheet.naturalWidth) return;
  const zoom = Number(get("zoom").value);
  canvas.width = width * zoom;
  canvas.height = height * zoom;
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = get("background").value;
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  const rect = current().frames[frame];
  ctx.drawImage(sheet, rect.x, rect.y, rect.w, rect.h, 0, 0, canvas.width, canvas.height);
  if (get("grid").checked) {
    ctx.strokeStyle = "#ffe484";
    ctx.strokeRect(.5, .5, canvas.width - 1, canvas.height - 1);
  }
  if (get("feet").checked) {
    ctx.fillStyle = "#ff8181";
    ctx.fillRect(0, (info.baseline + 1) * zoom - 1, canvas.width, 1);
  }
  get("status").textContent = (frame + 1) + " / " + current().frames.length
    + " · " + width + "×" + height + " · " + current().fps + " fps";
}
function setPlaying(value) {
  playing = value;
  last = 0;
  play.textContent = value ? "일시정지" : "재생";
  play.setAttribute("aria-pressed", String(value));
  cancelAnimationFrame(animationFrame);
  if (value) animationFrame = requestAnimationFrame(advance);
}
function step(direction) {
  const count = current().frames.length;
  frame = (frame + direction + count) % count;
  draw();
}
function advance(now) {
  if (!playing) return;
  if (!last) last = now;
  const interval = 1000 / (current().fps * Number(get("speed").value));
  if (now - last >= interval) {
    last = now;
    if (!current().loop && frame === current().frames.length - 1) { setPlaying(false); return; }
    step(1);
  }
  animationFrame = requestAnimationFrame(advance);
}
clip.addEventListener("change", () => { frame = 0; draw(); });
for (const id of ["zoom", "background", "grid", "feet"]) get(id).addEventListener("change", draw);
get("back").addEventListener("click", () => { setPlaying(false); step(-1); });
get("next").addEventListener("click", () => { setPlaying(false); step(1); });
play.addEventListener("click", () => { if (!playing && !current().loop && frame === current().frames.length - 1) { frame = 0; draw(); } setPlaying(!playing); });
sheet.onload = draw;
sheet.src = "data:image/png;base64," + info.png;
</script>
</html>
"""


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=Path.cwd())
    cli.add_argument("--entity-id", required=True)
    args = cli.parse_args()
    try:
        entity = slug(args.entity_id)
        folder = within(args.root.resolve(), Path("assets/generated") / entity)
        qa = json.loads((folder / f"{entity}_qa_report.json").read_text())
        if not qa["passed"]:
            raise ValueError("The current asset failed QA")
        atlas = json.loads((folder / f"{entity}_phaser4.json").read_text())["frames"]
        clips = {
            name: {**clip, "frames": [atlas[f"{name}/{index:03d}"]["frame"]
                                     for index in range(clip["frames"])]}
            for name, clip in qa["animations"].items()
        }
        info = {
            "entity": entity, "clips": clips, "cell": qa["cell"], "baseline": qa["foot_baseline_y"],
            "png": base64.b64encode((folder / f"{entity}_atlas.png").read_bytes()).decode(),
        }
        data = json.dumps(info, ensure_ascii=False).replace("<", "\\u003c")
        output = folder / "curation-cockpit.html"
        write_atomic(output, HTML.replace("__DATA__", data).encode())
        print(output)
        return 0
    except (OSError, KeyError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
