import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./checks",
  use: {
    browserName: "chromium",
    launchOptions: { executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined },
  },
});
