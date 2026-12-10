import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";

const require = createRequire(import.meta.url);
const fixture = mkdtempSync(join(tmpdir(), "gamedev-cloud-setup-"));
const browsersPath = join(fixture, "browsers");
const bin = join(fixture, "bin");
const modules = join(fixture, "node_modules");
const manifest = join(fixture, "package.json");
const lock = join(fixture, "package-lock.json");

function runSetup(env = {}) {
  const result = spawnSync("bash", ["scripts/setup-cloud.sh"], {
    cwd: fixture,
    env: { ...process.env, PATH: `${bin}:${process.env.PATH}`, TEST_REJECT_MANIFEST: "0", TEST_SKIP_REPAIR: "0", ...env },
    encoding: "utf8",
  });
  if (result.error) throw result.error;
  return result;
}

function expectSuccess(lines) {
  const result = runSetup();
  assert.equal(result.status, 0, result.stderr);
  assert.equal(result.stdout, `${lines.join("\n")}\n`);
}

try {
  process.env.PLAYWRIGHT_BROWSERS_PATH = browsersPath;
  const { registry } = await import("playwright-core/lib/coreBundle");
  const targets = registry.registry.resolveBrowsers(["chromium", "firefox", "webkit"], {});
  for (const target of targets) {
    const path = target.executablePath();
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, "", { mode: 0o755 });
  }
  const firefox = targets.find(({ name }) => name === "firefox");
  const firefoxPath = firefox.executablePath();
  const firefoxMarker = registry.browserDirectoryToMarkerFilePath(firefox.directory);
  process.env.TEST_FIREFOX_PATH = firefoxPath;
  process.env.TEST_FIREFOX_MARKER = firefoxMarker;

  mkdirSync(join(fixture, "scripts"));
  copyFileSync(new URL("setup-cloud.sh", import.meta.url), join(fixture, "scripts/setup-cloud.sh"));
  mkdirSync(bin);
  mkdirSync(join(modules, ".bin"), { recursive: true });
  symlinkSync(dirname(require.resolve("playwright-core/package.json")), join(modules, "playwright-core"), "dir");
  writeFileSync(join(modules, ".package-lock.json"), "{}");
  writeFileSync(manifest, '{"name":"fixture","dependencies":{"phaser":"4.2.1"}}');
  writeFileSync(lock, "{}");

  // Keep installation local so CI can cover the setup branches without downloading browsers again.
  const webkitLibs = join(fixture, ".tooling/webkit/usr/lib/x86_64-linux-gnu");
  mkdirSync(webkitLibs, { recursive: true });
  for (const name of ["libGLESv2.so.2", "libgtk-4.so.1"]) writeFileSync(join(webkitLibs, name), "");
  writeFileSync(join(bin, "npm"), `#!/usr/bin/env bash
set -euo pipefail
case "$*" in
  'ci --no-audit --no-fund')
    printf 'npm ci\\n'
    if [[ "$TEST_REJECT_MANIFEST" == 1 ]]; then exit 1; fi ;;
  'run assets:check') printf 'assets:check\\n' ;;
  *) exit 2 ;;
esac
`, { mode: 0o755 });
  writeFileSync(join(modules, ".bin/playwright"), `#!/usr/bin/env bash
set -euo pipefail
printf 'playwright %s\\n' "$*"
case "$*" in
  'install firefox')
    if [[ -f "$TEST_FIREFOX_MARKER" ]]; then exit 0; fi ;;
  'install --force firefox')
    if [[ "$TEST_SKIP_REPAIR" == 1 ]]; then exit 0; fi ;;
  *) exit 2 ;;
esac
touch "$TEST_FIREFOX_PATH" "$TEST_FIREFOX_MARKER"
chmod +x "$TEST_FIREFOX_PATH"
`, { mode: 0o755 });

  rmSync(firefoxPath);
  expectSuccess(["npm ci", "playwright install firefox", "assets:check"]);
  expectSuccess(["assets:check"]);

  writeFileSync(lock, "{}\n");
  expectSuccess(["npm ci", "assets:check"]);
  writeFileSync(manifest, '{"name":"fixture","dependencies":{"phaser":"4.2.0"}}');
  const rejected = runSetup({ TEST_REJECT_MANIFEST: "1" });
  assert.equal(rejected.status, 1);
  assert.equal(rejected.stdout, "npm ci\n");
  expectSuccess(["npm ci", "assets:check"]);
  expectSuccess(["assets:check"]);

  rmSync(firefoxPath);
  expectSuccess(["playwright install firefox", "playwright install --force firefox", "assets:check"]);
  assert.ok(existsSync(firefoxPath));
  expectSuccess(["assets:check"]);

  rmSync(firefoxPath);
  const failedRepair = runSetup({ TEST_SKIP_REPAIR: "1" });
  assert.equal(failedRepair.status, 1);
  assert.equal(failedRepair.stdout, "playwright install firefox\nplaywright install --force firefox\n");
  assert.match(failedRepair.stderr, /Missing Playwright executables after repair: firefox/);
  console.log("Phaser Cloud setup: cold install, warm reuse, invalidation and browser repair checks passed.");
} finally {
  rmSync(fixture, { recursive: true, force: true });
}
