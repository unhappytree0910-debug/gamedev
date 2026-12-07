import { expect, test } from "@playwright/test";

test("boots and responds to input in Canvas mode", async ({ page, hasTouch }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("./?renderer=canvas");
  const status = page.getByRole("status");
  await expect(status).toHaveText("게임 준비 완료");
  const canvas = page.locator("#game canvas");
  await expect(canvas).toBeVisible();
  await expect(canvas).toBeInViewport({ ratio: 0.99 });
  if (hasTouch) await canvas.tap();
  else await canvas.click();
  await expect(status).toHaveText("입력 확인");
  await expect(status).toBeInViewport({ ratio: 0.99 });
  await page.keyboard.press("Space");
  await expect(status).toHaveText("게임 준비 완료");
  expect(errors).toEqual([]);
});
