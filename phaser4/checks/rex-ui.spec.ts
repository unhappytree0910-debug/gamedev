import { expect, test } from "../tests/fixtures";

test("Phaser 4 boots a RexUI label and receives its input event", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("/checks/rex-ui.html");
  await expect(page.getByRole("status")).toHaveText("RexUI ready");
  await page.locator("#rex canvas").click({ position: { x: 160, y: 90 } });
  await expect(page.getByRole("status")).toHaveText("RexUI clicked");
  expect(errors).toEqual([]);
});
