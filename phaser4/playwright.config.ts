import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig, devices, webkit } from "@playwright/test";

const devURL = "http://127.0.0.1:4188/";
const buildURL = "http://127.0.0.1:4187/preview/";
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

export default defineConfig({
  testDir: "./tests",
  workers: process.env.CI ? 2 : 3,
  timeout: 25_000,
  use: { viewport: { width: 960, height: 680 }, trace: "retain-on-failure", screenshot: "only-on-failure" },
  projects: [
    { name: "development", use: { ...chromium, baseURL: devURL } },
    { name: "production", use: { ...chromium, baseURL: buildURL } },
    { name: "firefox", testIgnore: "**/webgl.spec.ts", use: { browserName: "firefox", baseURL: buildURL } },
    { name: "webkit", testIgnore: "**/webgl.spec.ts", use: { browserName: "webkit", baseURL: buildURL, launchOptions: webkitLaunch } },
    { name: "mobile-chromium", testIgnore: "**/webgl.spec.ts", use: { ...devices["Pixel 7"], ...chromium, baseURL: buildURL } },
    { name: "mobile-webkit", testIgnore: "**/webgl.spec.ts", use: {
      ...devices["iPhone 13"], baseURL: buildURL, launchOptions: webkitLaunch,
    } },
  ],
  webServer: [
    { command: "npm run dev -- --port 4188 --strictPort --bypass-lock", url: devURL },
    { command: "npm run preview -- --port 4187 --strictPort --bypass-lock --base /preview/", url: buildURL },
  ],
});
