import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig, devices, webkit } from "@playwright/test";
import type { AppServerOptions } from "./tests/fixtures";

const webkitBundle = fileURLToPath(new URL(".tooling/webkit/usr/", import.meta.url));
const webkitLibs = join(webkitBundle, "lib/x86_64-linux-gnu");
const localWebkit = existsSync(join(webkitLibs, "libgtk-4.so.1"))
  && existsSync(join(webkitLibs, "libGLESv2.so.2"));

// The stock WPE wrapper resets LD_LIBRARY_PATH. Preserve the local Cloud libraries when using it.
const webkitLaunch = localWebkit ? {
  executablePath: fileURLToPath(new URL("scripts/webkit-headless.sh", import.meta.url)),
  env: {
    ...process.env,
    GAMEDEV_WEBKIT_HEADLESS_DIR: join(dirname(webkit.executablePath()), "minibrowser-wpe"),
    LD_LIBRARY_PATH: [webkitLibs, process.env.LD_LIBRARY_PATH].filter(Boolean).join(":"),
    XDG_DATA_DIRS: [join(webkitBundle, "share"), process.env.XDG_DATA_DIRS || "/usr/local/share:/usr/share"].join(":"),
  },
} : undefined;

const chromium = {
  browserName: "chromium" as const,
  launchOptions: {
    args: ["--enable-unsafe-swiftshader"],
    executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined,
  },
};

export default defineConfig<AppServerOptions>({
  testDir: "./tests",
  workers: process.env.CI ? 2 : 3,
  timeout: 25_000,
  use: {
    appServerMode: "production",
    viewport: { width: 960, height: 680 },
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [
    { name: "development", use: { ...chromium, appServerMode: "development" } },
    { name: "production", use: chromium },
    { name: "firefox", testIgnore: "**/webgl.spec.ts", use: { browserName: "firefox" } },
    { name: "webkit", testIgnore: "**/webgl.spec.ts", use: { browserName: "webkit", launchOptions: webkitLaunch } },
    { name: "mobile-chromium", testIgnore: "**/webgl.spec.ts", use: { ...devices["Pixel 7"], ...chromium } },
    { name: "mobile-webkit", testIgnore: "**/webgl.spec.ts", use: {
      ...devices["iPhone 13"], launchOptions: webkitLaunch,
    } },
  ],
});
