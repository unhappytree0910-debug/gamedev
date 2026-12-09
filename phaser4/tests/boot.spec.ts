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

test("keeps the board and touch controls clear through rotation, completion and restart", async ({ page, hasTouch }) => {
  await page.setViewportSize({ width: 390, height: 740 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("./?renderer=canvas");
  const activate = async (name: string) => {
    const target = page.getByRole("button", { name, exact: true });
    if (hasTouch) await target.tap();
    else await target.click();
  };
  const fit = () => expect.poll(() => page.locator("canvas").evaluate((canvas) => {
    const box = canvas.getBoundingClientRect();
    const stage = document.querySelector(".stage")?.getBoundingClientRect();
    const header = document.querySelector(".page-header")?.getBoundingClientRect();
    const layout = document.querySelector(".layout");
    if (!layout) return false;
    const padding = getComputedStyle(layout);
    const safeLeft = Number.parseFloat(padding.paddingLeft);
    const safeRight = innerWidth - Number.parseFloat(padding.paddingRight);
    const buttons = [...document.querySelectorAll("[data-direction]")];
    return Boolean(stage && header && box.width > 250
      && box.left >= stage.left - 1 && box.right <= stage.right + 1
      && stage.left >= safeLeft && stage.right <= safeRight
      && box.top >= header.bottom && box.bottom <= stage.bottom + 1
      && document.documentElement.scrollWidth === innerWidth
      && buttons.every((button) => {
        const control = button.getBoundingClientRect();
        return control.width >= 44 && control.height >= 44 && control.top >= stage.bottom
          && control.left >= safeLeft && control.right <= safeRight && control.bottom <= innerHeight - 10;
      }));
  })).toBe(true);

  const start = page.getByRole("button", { name: "시작", exact: true });
  await expect(start).toBeVisible();
  await activate("시작");
  await activate("오른쪽으로 이동");
  await activate("오른쪽으로 이동");
  await expect(page.locator("#score")).toHaveText("1 / 3");
  await fit();
  const canvas = await page.locator("#game canvas").boundingBox();
  const upButton = await page.getByRole("button", { name: "위로 이동" }).boundingBox();
  if (!canvas || !upButton) throw new Error("Missing the portrait board or the direction button");
  expect(upButton.y - (canvas.y + canvas.height)).toBeLessThanOrEqual(20);
  await page.setViewportSize({ width: 844, height: 390 });
  await page.locator("html").evaluate((root) => {
    root.style.setProperty("--safe-left", "44px");
    root.style.setProperty("--safe-right", "24px");
  });
  await fit();
  await expect(page.locator("#score")).toHaveText("1 / 3");
  const up = "위로 이동";
  const right = "오른쪽으로 이동";
  const down = "아래로 이동";
  for (const direction of [up, up, right, right, down, right, right, down, down]) await activate(direction);
  await expect(page.getByRole("status")).toHaveText("유물을 모두 모았습니다.");
  await activate("다시 시작");
  await expect(page.locator("#score")).toHaveText("0 / 3");
  await fit();
});
