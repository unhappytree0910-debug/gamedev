import { expect, test } from "@playwright/test";

test("boots the production game under a subpath on a mobile viewport", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("./");
  await expect(page.getByRole("status")).toHaveText("게임 준비 완료");
  const canvas = page.locator("#game canvas");
  await expect(canvas).toBeVisible();
  await expect(canvas).toBeInViewport();
  expect(await page.evaluate(() => Object.hasOwn(window, "__HARNESS__"))).toBe(false);
  expect(errors).toEqual([]);
});
