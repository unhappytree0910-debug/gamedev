import { expect, test } from "@playwright/test";

test("boots with WebGL on desktop Chromium", async ({ page }) => {
  await page.goto("./");
  await expect(page.getByRole("status")).toHaveText("게임 준비 완료");
  expect(await page.locator("canvas").evaluate((node: HTMLCanvasElement) =>
    Boolean(node.getContext("webgl2") || node.getContext("webgl")))).toBe(true);
});
