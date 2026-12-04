import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { chromium, firefox, webkit } from "playwright";

for (const [command, args] of [
  ["node", ["--version"]], ["npm", ["--version"]], ["git", ["--version"]],
  ["ffmpeg", ["-version"]], ["magick", ["-version"]], ["gimp", ["--version"]],
  ["inkscape", ["--version"]], ["blender", ["--version"]],
]) {
  const result = spawnSync(command, args, { encoding: "utf8" });
  const firstLine = result.status === 0 && result.stdout.trim().split("\n")[0];
  console.log(`${command}: ${firstLine || "unavailable"}`);
}

for (const browser of [chromium, firefox, webkit]) {
  console.log(`${browser.name()}: ${existsSync(browser.executablePath()) ? "Playwright binary available" : "missing"}`);
}

const tools = {
  tiled: "editors/tiled.AppImage",
  libresprite: "editors/libresprite.AppImage",
  audacity: "editors/audacity.AppImage",
  ldtk: "editors/ldtk.AppImage",
  itch: "editors/itch/itch",
  jsfxr: "editors/jsfxr/index.html",
  "Phaser examples": "references/phaser-examples/public/src",
};
for (const [name, relative] of Object.entries(tools)) {
  const path = fileURLToPath(new URL(`../.tooling/${relative}`, import.meta.url));
  console.log(`${name}: ${existsSync(path) ? "available" : "optional download missing"}`);
}
