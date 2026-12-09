import { expect, test } from "@playwright/test";

test("pause gates input and restores keyboard focus, position, progress and audio choice", async ({ page, hasTouch }) => {
  await page.goto("./?renderer=canvas");
  await page.getByRole("button", { name: "시작", exact: true }).click();
  const right = page.getByRole("button", { name: "오른쪽으로 이동" });
  for (let step = 0; step < 2; step++) {
    if (hasTouch) await right.tap();
    else await right.click();
  }
  await expect(page.locator("#score")).toHaveText("1 / 3");

  const pause = page.locator("#pause");
  await pause.focus();
  await page.keyboard.press("Enter");
  const dialog = page.getByRole("dialog", { name: "일시정지" });
  const resume = dialog.getByRole("button", { name: "계속하기" });
  await expect(resume).toBeFocused();
  expect(await page.locator("html").evaluate((root) => getComputedStyle(root).overflowY)).toBe("hidden");
  await expect(dialog.locator("#pause-score")).toHaveText("1 / 3");
  await page.keyboard.press("ArrowUp");
  await page.keyboard.press("ArrowUp");
  await expect(dialog.locator("#pause-score")).toHaveText("1 / 3");

  await dialog.getByRole("button", { name: "사운드 켜짐" }).click();
  await dialog.getByRole("button", { name: "일시정지 닫기" }).click();
  await expect(dialog).toBeHidden();
  await expect(pause).toBeFocused();
  await expect(page.locator("#sound")).toHaveAttribute("aria-pressed", "false");
  await expect(page.locator("#relic-meter [data-filled]")).toHaveCount(1);

  await page.keyboard.down("Escape");
  await page.keyboard.down("Escape");
  await page.keyboard.up("Escape");
  await expect(dialog).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(pause).toBeFocused();

  for (const direction of ["Up", "Up", "Right", "Right", "Down", "Right", "Right", "Down", "Down"]) {
    await page.keyboard.press(`Arrow${direction}`);
  }
  await expect(page.locator("#score")).toHaveText("3 / 3");
});

test("the pause entrance has a 180 ms preset and reduced motion opens without an animation", async ({ page }) => {
  await page.goto("./?renderer=canvas");
  await page.getByRole("button", { name: "시작", exact: true }).click();
  const pause = page.locator("#pause");
  const dialog = page.getByRole("dialog", { name: "일시정지" });
  const timing = await pause.evaluate((button: HTMLButtonElement) => {
    button.click();
    return document.querySelector("dialog")?.getAnimations()[0]?.effect?.getTiming().duration;
  });
  expect(timing).toBe(180);

  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(dialog).toBeVisible();
  await expect.poll(() => dialog.evaluate((node) => node.getAnimations().length)).toBe(0);
  await dialog.getByRole("button", { name: "계속하기" }).click();
  const reduced = await pause.evaluate((button: HTMLButtonElement) => {
    button.click();
    return document.querySelector("dialog")?.getAnimations().length;
  });
  expect(reduced).toBe(0);
  await expect(dialog.getByRole("button", { name: "계속하기" })).toBeFocused();
});

test("a short landscape pause leaves the player's side of the board visible", async ({ page }) => {
  await page.setViewportSize({ width: 844, height: 390 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("./?renderer=canvas");
  await page.getByRole("button", { name: "시작", exact: true }).click();
  const dialog = page.getByRole("dialog", { name: "일시정지" });

  await page.keyboard.press("Escape");
  await expect(dialog).toBeVisible();
  const right = await dialog.boundingBox();
  const board = await page.locator("#game canvas").boundingBox();
  if (!board) throw new Error("Missing the fitted board");
  expect(right?.x).toBeGreaterThanOrEqual(board.x + board.width);

  await page.keyboard.press("Escape");
  for (let step = 0; step < 4; step++) await page.keyboard.press("ArrowRight");
  await page.keyboard.press("Escape");
  await expect(dialog).toBeVisible();
  const left = await dialog.boundingBox();
  expect(left && left.x + left.width).toBeLessThanOrEqual(board.x);
});

test("controls fit 320 px and long Korean and English copy can wrap", async ({ page, hasTouch }) => {
  await page.setViewportSize({ width: 320, height: 667 });
  await page.goto("./?renderer=canvas");
  const start = page.getByRole("button", { name: "시작", exact: true });
  await expect(start).toBeVisible();
  const box = await start.boundingBox();
  expect(box && box.y + box.height).toBeLessThanOrEqual(667);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  if (hasTouch) await start.tap();
  else await start.click();
  if (hasTouch) await page.locator("#pause").tap();
  else await page.locator("#pause").click();
  const modal = page.getByRole("dialog");
  for (const label of [
    "지금까지 발견한 세 가지 유물의 위치를 보존합니다. 다시 시작하기 전까지 현재 탐사 위치에서 계속 움직일 수 있습니다.",
    "All collected relics and your current position will be preserved when you return to this exploration.",
  ]) {
    await page.locator("#pause-description").evaluate((node, text) => { node.textContent = text; }, label);
    const size = await modal.evaluate((node) => ({
      horizontal: node.scrollWidth - node.clientWidth,
      vertical: node.scrollHeight - node.clientHeight,
    }));
    expect(size.horizontal).toBeLessThanOrEqual(1);
    expect(size.vertical).toBeLessThanOrEqual(1);
  }
  const resume = modal.getByRole("button", { name: "계속하기" });
  expect((await resume.boundingBox())?.height).toBeGreaterThanOrEqual(44);
});
