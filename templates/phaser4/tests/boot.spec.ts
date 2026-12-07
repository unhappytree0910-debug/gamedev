import { expect, test } from "@playwright/test";

test("boots the production game under a subpath on a mobile viewport", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("./?renderer=canvas");
  const status = page.getByRole("status");
  await expect(status).toHaveText("게임 준비 완료");
  const canvas = page.locator("#game canvas");
  await expect(canvas).toBeVisible();
  await expect(canvas).toBeInViewport({ ratio: 0.99 });
  await canvas.tap();
  await expect(status).toHaveText("입력 확인");
  await expect(status).toBeInViewport({ ratio: 0.99 });
  expect(errors).toEqual([]);
});
