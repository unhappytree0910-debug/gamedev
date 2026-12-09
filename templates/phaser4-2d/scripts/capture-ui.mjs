import { execFileSync } from "node:child_process";
import { mkdir } from "node:fs/promises";
import { join, resolve } from "node:path";
import { chromium } from "@playwright/test";
import { createServer } from "vite";

const folder = resolve(process.argv[2] ?? "docs/ui-pipeline/evidence");
const prefix = process.argv[3] ?? "after";
await mkdir(folder, { recursive: true });

const server = await createServer({ server: { host: "127.0.0.1", port: 0 } });
let browser;
const views = [
  ["desktop", { width: 1440, height: 900 }],
  ["mobile", { width: 390, height: 844 }],
  ["compact", { width: 320, height: 667 }],
  ["landscape", { width: 844, height: 390 }],
];

try {
  await server.listen();
  const address = server.httpServer?.address();
  if (!address || typeof address === "string") throw new Error("Missing preview listener");
  browser = await chromium.launch();
  for (const [name, viewport] of views) {
    const page = await browser.newPage({
      viewport, deviceScaleFactor: 1, hasTouch: name !== "desktop", reducedMotion: "reduce",
    });
    await page.goto(`http://127.0.0.1:${address.port}/?renderer=canvas`);
    const start = page.getByRole("button", { name: "시작", exact: true });
    await start.waitFor();
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: join(folder, `${prefix}-${name}.png`), fullPage: true });
    await start.click();
    const move = page.getByRole("button", { name: "오른쪽으로 이동" });
    await move.click();
    await move.click();
    await page.locator("#pause").click();
    await page.getByRole("button", { name: "계속하기" }).waitFor();
    await page.evaluate(() => document.fonts.ready);
    if (name !== "landscape") {
      await page.screenshot({ path: join(folder, `${prefix}-pause-${name}.png`) });
    }
    if (name === "desktop") {
      await page.getByRole("button", { name: "계속하기" }).click();
      for (const direction of ["Up", "Up", "Right", "Right", "Down", "Right", "Right", "Down", "Down"]) {
        await page.keyboard.press(`Arrow${direction}`);
      }
      await page.getByRole("button", { name: "다시 시작" }).waitFor();
      await page.screenshot({ path: join(folder, `${prefix}-complete.png`), fullPage: true });
    }
    await page.close();
  }
} finally {
  await Promise.all([browser?.close(), server.close()]);
}
const source = join(folder, `${prefix}-desktop.png`);
for (const [name, args] of [
  ["grayscale", ["-colorspace", "Gray", "-resize", "45%"]],
  ["blur", ["-blur", "0x12", "-resize", "45%"]],
  ["thumbnail", ["-resize", "28%"]],
]) {
  execFileSync("magick", [source, ...args, "-quality", "83", join(folder, `${prefix}-${name}.webp`)]);
}
