import { spawnSync } from "node:child_process";
import { access, mkdir, readFile, rm, writeFile } from "node:fs/promises";
import { basename, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const [scenarioArg, outputArg] = process.argv.slice(2);
const scenarioPath = scenarioArg ? resolve(scenarioArg) : resolve(root, "tests/scenarios/smoke_sensory.json");
const outputDir = outputArg ? resolve(outputArg) : resolve(root, "artifacts/sensory");
const sheetPath = resolve(outputDir, "contact_sheet.png");
const stitcher = process.env.HARNESS_STITCHER || resolve(root, "../../core/validators/stitch_contact_sheet.py");
const frameMetadata = [];
const telemetry = {
  engine: "phaser4",
  scenario: basename(scenarioPath, ".json"),
  total_frames: 0,
  errors: [],
  warnings: [],
  orphan_nodes: 0,
  min_fps: null,
  assertions: [],
};

const comparisons = new Map([
  ["eq", (actual, expected) => actual === expected],
  ["lt", (actual, expected) => typeof actual === "number" && actual < expected],
  ["gt", (actual, expected) => typeof actual === "number" && actual > expected],
]);

function validateScenario(scenario) {
  const { name, total_frames: total, dt_ms: dt = 16.6667, inputs, captures, assertions } = scenario;
  if (typeof name !== "string" || !name || !Number.isSafeInteger(total) || total < 1 ||
      !Number.isFinite(dt) || dt <= 0 ||
      !Array.isArray(inputs) || !Array.isArray(captures) || !Array.isArray(assertions)) {
    throw new Error("Invalid scenario header or timeline");
  }
  for (const entry of [...inputs, ...captures, ...assertions]) {
    if (!Number.isSafeInteger(entry?.frame) || entry.frame < 0 || entry.frame > total) {
      throw new Error("Scenario event frames must be integers within the timeline");
    }
  }
  for (const { frame, action, pressed } of inputs) {
    if (frame >= total || !["string", "number"].includes(typeof action) || typeof pressed !== "boolean") {
      throw new Error("Each input needs an action and a boolean pressed value before the final frame");
    }
  }
  if (captures.length < 1 || captures.length > 9 ||
      captures.some(({ frame, label }) => frame === 0 || typeof label !== "string" || !label)) {
    throw new Error("Expected one to nine labeled captures after frame zero");
  }
  for (const { name: label, path, op, value } of assertions) {
    if (typeof label !== "string" || !label || typeof path !== "string" ||
        !/^\w+(\.\w+)*$/.test(path) || !comparisons.has(op) ||
        (op === "eq" ? !["string", "number", "boolean"].includes(typeof value) && value !== null :
          !Number.isFinite(value))) {
      throw new Error("Each assertion needs a name, state path, supported operator and expected value");
    }
  }
  return { name, total, dt, inputs, captures, assertions };
}

function recordAssertion(name, passed, detail) {
  telemetry.assertions.push({ name, passed, detail });
}

function assertState({ name, path, op, value }, state) {
  const actual = path.split(".").reduce((entry, key) => {
    return entry != null && Object.hasOwn(entry, key) ? entry[key] : undefined;
  }, state);
  const passed = comparisons.get(op)(actual, value);
  recordAssertion(name, passed, `Frame ${state.frame}: ${path} was ${JSON.stringify(actual)}; expected ${op} ${JSON.stringify(value)}`);
}

function errorMessage(error) {
  return error instanceof Error ? error.message : String(error);
}

let server;
let browser;
let page;
await mkdir(outputDir, { recursive: true });
await rm(sheetPath, { force: true });
try {
  const scenario = validateScenario(JSON.parse(await readFile(scenarioPath, "utf8")));
  telemetry.scenario = scenario.name;
  await access(resolve(root, "work/sensory-dist/sensory.html"));
  const { chromium } = await import("@playwright/test");
  const { preview } = await import("vite");
  server = await preview({ root, mode: "sensory", preview: { host: "127.0.0.1", port: 0, open: false } });

  browser = await chromium.launch({
    headless: true,
    executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined,
    args: [
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-webgl",
      "--ignore-gpu-blocklist",
      "--mute-audio",
      "--enable-unsafe-swiftshader",
    ],
  });
  page = await browser.newPage({ viewport: { width: 1024, height: 640 }, deviceScaleFactor: 1 });
  page.on("console", (message) => {
    if (message.type() === "error") telemetry.errors.push(`Console: ${message.text()}`);
    if (message.type() === "warning") telemetry.warnings.push(message.text());
  });
  page.on("pageerror", (error) => telemetry.errors.push(`Page: ${errorMessage(error)}`));
  await page.addInitScript(() => {
    window.__SENSORY_CONTEXT_ERRORS__ = [];
    document.addEventListener("webglcontextlost", (event) => {
      window.__SENSORY_CONTEXT_ERRORS__.push(event.statusMessage || "WebGL context lost");
    }, true);
  });

  await page.goto(new URL("sensory.html", server.resolvedUrls.local[0]).href);
  await page.waitForFunction(() => window.__HARNESS__?.ready, undefined, { timeout: 15_000 });
  const initial = await page.evaluate(() => window.__HARNESS__.getState());
  recordAssertion(
    "SwiftShader WebGL2",
    initial.renderer.api.startsWith("WebGL 2.0") && /swiftshader/i.test(initial.renderer.device),
    `${initial.renderer.api} / ${initial.renderer.device}`,
  );

  const checkpoints = new Map();
  const events = [...scenario.inputs, ...scenario.captures, ...scenario.assertions];
  for (const frame of new Set([0, scenario.total, ...events.map((event) => event.frame)])) {
    checkpoints.set(frame, { inputs: [], captures: [], assertions: [] });
  }
  for (const event of scenario.inputs) checkpoints.get(event.frame).inputs.push(event);
  for (const event of scenario.captures) checkpoints.get(event.frame).captures.push(event);
  for (const event of scenario.assertions) checkpoints.get(event.frame).assertions.push(event);

  const canvas = page.locator("#game canvas");
  const activeInputs = new Set();
  for (const [frame, checkpoint] of [...checkpoints].sort(([a], [b]) => a - b)) {
    const count = frame - telemetry.total_frames;
    const state = await page.evaluate(({ count, dt }) => {
      window.__HARNESS__.stepFrames(count, dt);
      return window.__HARNESS__.getState();
    }, { count, dt: scenario.dt });
    if (state.frame !== frame) throw new Error(`Expected frame ${frame}, got ${state.frame}`);
    telemetry.total_frames = state.frame;
    telemetry.orphan_nodes = Math.max(telemetry.orphan_nodes, state.orphanNodes);
    const fps = Number(state.fps.toFixed(2));
    if (count > 0) telemetry.min_fps = Math.min(telemetry.min_fps ?? fps, fps);

    for (const assertion of checkpoint.assertions) assertState(assertion, state);
    for (const { label } of checkpoint.captures) {
      const index = frameMetadata.length;
      const file = `frame_${String(index).padStart(2, "0")}.png`;
      await canvas.screenshot({ path: resolve(outputDir, file) });
      frameMetadata.push({ index, frame, label, active_inputs: [...activeInputs].map(String).sort(), fps, file });
    }

    if (checkpoint.inputs.length > 0) {
      await page.evaluate((inputs) => {
        for (const { action, pressed } of inputs) window.__HARNESS__.setAction(action, pressed);
      }, checkpoint.inputs);
      for (const { action, pressed } of checkpoint.inputs) {
        if (pressed) activeInputs.add(action);
        else activeInputs.delete(action);
      }
    }
  }
} catch (error) {
  telemetry.errors.push(errorMessage(error));
} finally {
  if (page && !page.isClosed()) {
    try {
      const losses = await page.evaluate(() => window.__SENSORY_CONTEXT_ERRORS__ ?? []);
      telemetry.errors.push(...losses.map((loss) => `WebGL context lost: ${loss}`));
    } catch (error) {
      telemetry.errors.push(`Could not collect WebGL context events: ${errorMessage(error)}`);
    }
  }
  await browser?.close().catch((error) => telemetry.errors.push(errorMessage(error)));
  await server?.close().catch((error) => telemetry.errors.push(errorMessage(error)));
  const metaPath = resolve(outputDir, "frames_meta.json");
  await writeFile(metaPath, `${JSON.stringify(frameMetadata, null, 2)}\n`);
  if (frameMetadata.length > 0) {
    const stitch = spawnSync(process.env.PYTHON_BIN || "python3", [
      stitcher, "--frames-dir", outputDir, "--meta", metaPath, "--out", sheetPath,
    ], { stdio: "inherit" });
    if (stitch.status !== 0) {
      telemetry.errors.push(`Contact sheet: ${stitch.error?.message ?? stitch.signal ?? `exit ${stitch.status}`}`);
    }
  }
  await writeFile(resolve(outputDir, "telemetry.json"), `${JSON.stringify(telemetry, null, 2)}\n`);
}

const failures = telemetry.assertions.filter(({ passed }) => !passed);
if (telemetry.errors.length || telemetry.orphan_nodes !== 0 || failures.length) {
  for (const error of telemetry.errors) console.error(error);
  for (const { name, detail } of failures) console.error(`${name}: ${detail}`);
  process.exitCode = 1;
}
console.log(`Sensory playtest: ${telemetry.total_frames} frames, ${frameMetadata.length} PNGs in ${outputDir}`);
