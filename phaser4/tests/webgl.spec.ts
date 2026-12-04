import { expect, test } from "@playwright/test";

test("boots with WebGL on desktop Chromium", async ({ page }) => {
  await page.goto("./");
  await expect(page.getByRole("button", { name: "시작", exact: true })).toBeEnabled();
  expect(await page.locator("canvas").evaluate((node: HTMLCanvasElement) =>
    Boolean(node.getContext("webgl2") || node.getContext("webgl")))).toBe(true);
});
