import { expect, test } from "./fixtures";

test("starts gameplay and collects a relic with WebGL on desktop Chromium", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("./");
  const start = page.getByRole("button", { name: "시작", exact: true });
  await expect(start).toBeEnabled();
  expect(await page.locator("canvas").evaluate((node: HTMLCanvasElement) =>
    Boolean(node.getContext("webgl2") || node.getContext("webgl")))).toBe(true);
  await start.click();
  await page.keyboard.press("ArrowRight");
  await page.keyboard.press("ArrowRight");
  await expect(page.locator("#score")).toHaveText("1 / 3");
  expect(errors).toEqual([]);
});
