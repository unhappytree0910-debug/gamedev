import Phaser from "phaser";

export const display: Phaser.Types.Core.GameConfig = {
  pixelArt: true,
  scale: { mode: Phaser.Scale.NONE, width: 320, height: 180 },
  callbacks: { postBoot: fitCanvas },
};

function fitCanvas(game: Phaser.Game) {
  const { canvas, scale } = game;
  const parent = canvas.parentElement;
  if (!parent) return;

  parent.classList.add("pixel-art");
  parent.style.aspectRatio = `${scale.width} / ${scale.height}`;

  const resize = () => {
    const ratio = window.devicePixelRatio;
    const { left, top, right, bottom } = parent.getBoundingClientRect();
    const x = Math.ceil(left * ratio);
    const y = Math.ceil(top * ratio);
    const width = Math.floor(right * ratio) - x;
    const height = Math.floor(bottom * ratio) - y;
    const zoom = Math.max(1, Math.floor(Math.min(width / scale.width, height / scale.height)));

    // Align both the size and origin to physical pixels, including on fractional-DPR screens.
    const offsetX = x - left * ratio + Math.max(0, Math.floor((width - scale.width * zoom) / 2));
    const offsetY = y - top * ratio + Math.max(0, Math.floor((height - scale.height * zoom) / 2));
    canvas.style.marginLeft = `${offsetX / ratio}px`;
    canvas.style.marginTop = `${offsetY / ratio}px`;
    scale.setZoom(zoom / ratio);
  };

  let resolution = matchMedia(`(resolution: ${window.devicePixelRatio}dppx)`);
  const onResolutionChange = () => {
    resolution.removeEventListener("change", onResolutionChange);
    resolution = matchMedia(`(resolution: ${window.devicePixelRatio}dppx)`);
    resolution.addEventListener("change", onResolutionChange);
    resize();
  };
  const observer = new ResizeObserver(resize);
  observer.observe(parent);
  window.addEventListener("resize", resize);
  resolution.addEventListener("change", onResolutionChange);
  game.events.once(Phaser.Core.Events.DESTROY, () => {
    observer.disconnect();
    window.removeEventListener("resize", resize);
    resolution.removeEventListener("change", onResolutionChange);
  });
  resize();
}
