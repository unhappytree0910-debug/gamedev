import { expect, test } from "@playwright/test";

for (const ratio of [1, 1.25, 2]) {
  test.describe(`pixel art at device pixel ratio ${ratio}`, () => {
    test.use({ deviceScaleFactor: ratio, isMobile: false });

    test("keeps the canvas on a uniform physical-pixel grid after resize", async ({ page }) => {
      const canvas = page.locator("#game canvas");
      await page.setViewportSize({ width: 393, height: 739 });
      await page.goto("./");
      await expect(canvas).toHaveCSS("image-rendering", "pixelated");

      for (const [width, height] of [[393, 739], [1107, 739], [300, 739], [884, 393]]) {
        await page.setViewportSize({ width, height });
        await expect.poll(() => canvas.evaluate((element: HTMLCanvasElement) => {
          const { left, top, width, height } = element.getBoundingClientRect();
          const parent = element.parentElement?.getBoundingClientRect();
          if (!parent) throw new Error("Missing canvas container");
          const ratio = window.devicePixelRatio;
          const widthRatio = (width * ratio) / element.width;
          const heightRatio = (height * ratio) / element.height;
          const availableWidth = Math.floor(parent.right * ratio) - Math.ceil(parent.left * ratio);
          const availableHeight = Math.floor(parent.bottom * ratio) - Math.ceil(parent.top * ratio);
          const fitted = Math.max(1, Math.floor(Math.min(
            availableWidth / element.width,
            availableHeight / element.height,
          )));
          return Math.max(
            Math.abs(widthRatio - fitted),
            Math.abs(heightRatio - fitted),
            Math.abs(left * ratio - Math.round(left * ratio)),
            Math.abs(top * ratio - Math.round(top * ratio)),
          );
        })).toBeLessThan(0.04);
      }
    });
  });
}
