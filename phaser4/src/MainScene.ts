import Phaser from "phaser";
import { duration } from "./ui/motion";

const board = { columns: 11, rows: 7, tile: 32, x: 16, y: 12 };
export const field = { width: 384, height: 248 };

export type Direction = "up" | "down" | "left" | "right";
export type View = "loading" | "ready" | "playing" | "paused" | "complete" | "error";

interface SandboxCallbacks {
  onProgress: (progress: number) => void;
  onView: (view: View) => void;
  onScore: (score: number, total: number) => void;
}

const moves: Record<Direction, readonly [number, number]> = {
  up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0],
};
const origin = { x: 2, y: 3 };
const relicCells = [{ x: 4, y: 3 }, { x: 6, y: 2 }, { x: 8, y: 4 }];
const blocked = new Set(["5,2", "5,4", "7,3"]);
const sceneAssets = "assets/sandbox/";

function point(x: number, y: number) {
  return [board.x + (x + 0.5) * board.tile, board.y + (y + 0.5) * board.tile] as const;
}

export class MainScene extends Phaser.Scene {
  private view: View = "loading";
  private cell = { ...origin };
  private relics = new Map<string, Phaser.GameObjects.Image>();
  private hero!: Phaser.GameObjects.Image;
  private collectedTiles!: Phaser.GameObjects.Graphics;
  private portraitMarkers!: Phaser.GameObjects.Graphics;
  private pickupMarks!: Phaser.GameObjects.Graphics;
  private blockedMove!: Phaser.GameObjects.Graphics;
  private sparks = new Set<Phaser.GameObjects.Image>();
  private motion = matchMedia("(prefers-reduced-motion: reduce)");
  private portrait = matchMedia("(max-width: 530px) and (orientation: portrait)");

  constructor(private callbacks: SandboxCallbacks) {
    super("sandbox");
  }

  preload() {
    this.load.setBaseURL(import.meta.env.BASE_URL);
    this.load.on(Phaser.Loader.Events.PROGRESS, this.callbacks.onProgress);
    this.load.once(Phaser.Loader.Events.COMPLETE, () => {
      this.load.off(Phaser.Loader.Events.PROGRESS, this.callbacks.onProgress);
    });
    this.load.atlas("sandbox", `${sceneAssets}atlas.png`, `${sceneAssets}atlas.json`);
    this.load.image("spark", `${sceneAssets}spark.png`);
    for (const sound of ["pickup", "complete"]) {
      this.load.audio(sound, [`${sceneAssets}${sound}.ogg`, `${sceneAssets}${sound}.mp3`]);
    }
  }

  create() {
    this.game.canvas.setAttribute("aria-label", "유물 수집 실습 경기장");
    if (!this.textures.exists("sandbox") || !this.textures.exists("spark")) {
      this.setView("error");
      return;
    }
    this.drawBoard();
    this.collectedTiles = this.add.graphics().setDepth(1);
    this.portraitMarkers = this.add.graphics().setVisible(this.portrait.matches);
    this.pickupMarks = this.add.graphics().setDepth(3);
    this.blockedMove = this.add.graphics().setDepth(3);
    this.hero = this.add.image(...point(origin.x, origin.y), "sandbox", "hero").setScale(1.9).setDepth(2);
    const updateMarkerVisibility = () => this.portraitMarkers.setVisible(this.portrait.matches);
    this.portrait.addEventListener("change", updateMarkerVisibility);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.portrait.removeEventListener("change", updateMarkerVisibility);
    });
    this.resetBoard();
    this.setView("ready");
  }

  private drawBoard() {
    const surface = this.add.graphics();
    surface.fillStyle(0x0a1117, 1).fillRoundedRect(8, 4, 368, 240, 9);
    surface.lineStyle(1, 0x40515a, 1).strokeRoundedRect(8, 4, 368, 240, 9);
    for (let y = 0; y < board.rows; y++) {
      for (let x = 0; x < board.columns; x++) {
        const [px, py] = point(x, y);
        const atEdge = x === 0 || y === 0 || x === board.columns - 1 || y === board.rows - 1;
        const stone = atEdge || blocked.has(`${x},${y}`);
        surface.fillStyle((x + y) % 2 === 0 ? 0x162632 : 0x1b2d37, 1);
        surface.fillRect(px - 15, py - 15, 30, 30);
        if (stone) this.add.image(px, py, "sandbox", "wall").setScale(1.92).setTint(0x7f9a9c);
      }
    }
    for (const x of [0, board.columns - 1]) {
      for (const y of [1, board.rows - 2]) {
        this.add.image(...point(x, y), "sandbox", "torch").setScale(1.8);
      }
    }
  }

  private drawPortraitMarkers() {
    const markers = this.portraitMarkers.clear();
    for (const relic of this.relics.values()) {
      markers.fillStyle(0x1a5562, 0.85).fillCircle(relic.x, relic.y, 11);
    }
    const [x, y] = point(this.cell.x, this.cell.y);
    markers.lineStyle(1.5, 0xffe4a6, 0.9).strokeRoundedRect(x - 13, y - 13, 26, 26, 4);
  }

  private setView(view: View) {
    this.view = view;
    this.callbacks.onView(view);
  }

  private resetBoard() {
    this.clearEffects();
    this.blockedMove.clear();
    this.collectedTiles.clear();
    this.pickupMarks.clear();
    for (const relic of this.relics.values()) relic.destroy();
    this.relics.clear();
    this.cell = { ...origin };
    this.hero.setPosition(...point(this.cell.x, this.cell.y)).setFlipX(false);
    for (const cell of relicCells) {
      const [x, y] = point(cell.x, cell.y);
      const relic = this.add.image(x, y, "sandbox", "relic").setScale(1.65);
      this.relics.set(`${cell.x},${cell.y}`, relic);
    }
    this.drawPortraitMarkers();
    this.callbacks.onScore(0, relicCells.length);
  }

  start() {
    if (this.view === "ready" || this.view === "complete") {
      this.resetBoard();
      this.setView("playing");
    }
  }

  resume() {
    if (this.view === "paused") this.setView("playing");
  }

  get playerOnLeft() {
    return this.cell.x <= (board.columns - 1) / 2;
  }

  pause() {
    if (this.view !== "playing") return;
    this.clearEffects();
    this.blockedMove.clear();
    this.setView("paused");
  }

  move(direction: Direction) {
    if (this.view !== "playing") return;
    const [dx, dy] = moves[direction];
    const x = this.cell.x + dx;
    const y = this.cell.y + dy;
    const key = `${x},${y}`;
    this.blockedMove.clear();
    if (x <= 0 || y <= 0 || x >= board.columns - 1 || y >= board.rows - 1 || blocked.has(key)) {
      const [px, py] = point(this.cell.x, this.cell.y);
      const edgeX = px + dx * 14;
      const edgeY = py + dy * 14;
      this.blockedMove.lineStyle(2, 0xedb664, 1)
        .lineBetween(edgeX - dy * 8, edgeY - dx * 8, edgeX + dy * 8, edgeY + dx * 8);
      return;
    }
    this.cell = { x, y };
    this.hero.setPosition(...point(x, y));
    if (dx) this.hero.setFlipX(dx < 0);
    const relic = this.relics.get(key);
    this.relics.delete(key);
    this.drawPortraitMarkers();
    if (!relic) return;
    relic.destroy();
    const [px, py] = point(x, y);
    this.collectedTiles.lineStyle(1, 0x78cfc5, 0.85)
      .strokeRoundedRect(px - 14, py - 14, 28, 28, 4);
    // Keep the receipt legible at the tile corner, even while the hero occupies the tile.
    this.pickupMarks.fillStyle(0x12272b, 1).fillRoundedRect(px + 2, py - 15, 13, 12, 3);
    this.pickupMarks.lineStyle(2, 0xa5ffdf, 1)
      .beginPath().moveTo(px + 5, py - 9).lineTo(px + 8, py - 6).lineTo(px + 12, py - 12).strokePath();
    if (!this.motion.matches) this.showSpark(x, y);
    this.callbacks.onScore(relicCells.length - this.relics.size, relicCells.length);
    const sound = this.relics.size ? "pickup" : "complete";
    if (this.cache.audio.exists(sound)) this.sound.play(sound, { volume: 0.45 });
    if (!this.relics.size) this.setView("complete");
  }

  clearEffects() {
    for (const spark of this.sparks) {
      this.tweens.killTweensOf(spark);
      spark.destroy();
    }
    this.sparks.clear();
  }

  private showSpark(x: number, y: number) {
    const spark = this.add.image(...point(x, y), "spark").setScale(0.5).setDepth(1);
    this.sparks.add(spark);
    this.tweens.add({
      targets: spark, alpha: 0, scale: 1.25, duration: duration("spark"), onComplete: () => {
        this.sparks.delete(spark);
        spark.destroy();
      },
    });
  }
}
