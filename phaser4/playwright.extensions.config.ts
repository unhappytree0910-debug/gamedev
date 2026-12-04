import { defineConfig } from "@playwright/test";

const baseURL = "http://127.0.0.1:4195";

export default defineConfig({
  testDir: "./checks",
  use: {
    baseURL,
    browserName: "chromium",
    launchOptions: { executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined },
  },
  webServer: {
    command: "npm run dev -- --port 4195 --strictPort --bypass-lock",
    url: baseURL,
  },
});
