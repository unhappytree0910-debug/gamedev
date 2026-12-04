import { defineConfig, devices } from "@playwright/test";

const url = "http://127.0.0.1:4191/preview/";

export default defineConfig({
  testDir: "tests",
  use: {
    ...devices["Pixel 7"],
    baseURL: url,
    launchOptions: {
      args: ["--enable-unsafe-swiftshader"],
      executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE || undefined,
    },
  },
  webServer: {
    command: "npm run preview -- --port 4191 --strictPort --base /preview/ --bypass-lock",
    url,
  },
});
