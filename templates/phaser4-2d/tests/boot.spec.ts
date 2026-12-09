import { expect, test } from "@playwright/test";

test("loads the atlas, Korean font and canvas without browser errors", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("requestfailed", (request) => errors.push(request.url()));
  page.on("response", (response) => {
    if (response.status() >= 400) errors.push(response.url());
  });
  const atlas = page.waitForResponse((response) => response.url().endsWith("/assets/sandbox/atlas.json"));
  await page.goto("./?renderer=canvas");
  expect((await atlas).ok()).toBe(true);
  await expect(page.getByRole("button", { name: "시작", exact: true })).toBeEnabled();
  await expect(page.locator("#game canvas")).toHaveCount(1);
  expect(await page.locator("canvas").evaluate((node: HTMLCanvasElement) => Boolean(node.getContext("2d"))))
    .toBe(true);
  expect(await page.evaluate(async () => {
    const faces = await document.fonts.load('16px "Noto Sans KR Variable"', "유물");
    return faces.length > 0 && faces.every((face) => face.status === "loaded");
  })).toBe(true);
  expect(errors).toEqual([]);
});

test("collects, pauses, completes, restarts and remembers the audio setting", async ({ page }) => {
  await page.goto("./?renderer=canvas");
  await page.getByRole("button", { name: "사운드 켜짐" }).click();
  await expect(page.getByRole("button", { name: "사운드 꺼짐" })).toHaveAttribute("aria-pressed", "false");
  await page.reload();
  await expect(page.getByRole("button", { name: "사운드 꺼짐" })).toHaveAttribute("aria-pressed", "false");
  await page.getByRole("button", { name: "시작", exact: true }).click();
  for (const key of ["ArrowRight", "d"]) await page.keyboard.press(key);
  await expect(page.locator("#score")).toHaveText("1 / 3");
  await page.keyboard.press("Escape");
  await expect(page.getByRole("status")).toHaveText("게임을 일시정지했습니다.");
  await page.keyboard.press("ArrowUp");
  await page.getByRole("button", { name: "계속하기" }).click();
  for (const key of ["Up", "Up", "Right", "Right", "Down", "Right", "Right", "Down", "Down"]) {
    await page.keyboard.press(`Arrow${key}`);
  }
  await expect(page.getByRole("status")).toHaveText("유물을 모두 모았습니다.");
  await expect(page.locator("#score")).toHaveText("3 / 3");
  await page.getByRole("button", { name: "다시 시작" }).click();
  await expect(page.locator("#score")).toHaveText("0 / 3");
});

test("fits a narrow viewport and offers touch directions", async ({ page, hasTouch }) => {
  await page.setViewportSize({ width: 390, height: 740 });
  await page.goto("./?renderer=canvas");
  const start = page.getByRole("button", { name: "시작", exact: true });
  if (hasTouch) await start.tap();
  else await start.click();
  const right = page.getByRole("button", { name: "오른쪽으로 이동" });
  for (let step = 0; step < 2; step++) {
    if (hasTouch) await right.tap();
    else await right.click();
  }
  await expect(page.locator("#score")).toHaveText("1 / 3");
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  const fit = () => expect.poll(async () => page.locator("canvas").evaluate((canvas) => {
    const stage = document.querySelector(".stage")?.getBoundingClientRect();
    const box = canvas.getBoundingClientRect();
    return Boolean(stage && box.width > 250 && box.left >= stage.left - 1 && box.right <= stage.right + 1);
  })).toBe(true);
  await fit();
  await page.setViewportSize({ width: 844, height: 390 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(844);
  await fit();
});
