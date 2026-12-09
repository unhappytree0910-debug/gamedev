import Phaser from "phaser";
import { SensoryScene } from "./SensoryScene";

const DEFAULT_DT_MS = 16.6667;
const actions = new Map([
  ["left", "LEFT"],
  ["right", "RIGHT"],
  ["jump", "SPACE"],
  ["attack", "X"],
]);
const keyboardCodes = new Map([
  [37, { code: "ArrowLeft", key: "ArrowLeft" }],
  [38, { code: "ArrowUp", key: "ArrowUp" }],
  [39, { code: "ArrowRight", key: "ArrowRight" }],
  [40, { code: "ArrowDown", key: "ArrowDown" }],
  [32, { code: "Space", key: " " }],
]);
const phaserCodes: Readonly<Record<string, number>> = Phaser.Input.Keyboard.KeyCodes;

function resolveKeyCode(action: string | number) {
  if (typeof action === "number") return action;
  const mapped = actions.get(action) ?? action;
  const domCode = [...keyboardCodes].find(([, key]) => key.code === mapped)?.[0];
  const letter = /^Key([A-Z])$/.exec(mapped)?.[1];
  if (domCode !== undefined) return domCode;
  if (Object.hasOwn(phaserCodes, letter ?? mapped.toUpperCase())) {
    return phaserCodes[letter ?? mapped.toUpperCase()];
  }
  return /^\d+$/.test(mapped) ? Number(mapped) : NaN;
}

interface SensoryHarness {
  readonly ready: boolean;
  stepFrames(count: number, dtMs?: number): void;
  setAction(action: string | number, pressed: boolean): void;
  getState(): {
    sceneKey: string | null;
    fps: number;
    frame: number;
    timeMs: number;
    physicsBodyCount: number;
    orphanNodes: number;
    renderer: { api: string; device: string };
    player: {
      x: number;
      y: number;
      velocityX: number;
      velocityY: number;
      grounded: boolean;
      attacking: boolean;
      attacks: number;
    } | null;
  };
}

declare global {
  interface Window {
    __HARNESS__?: SensoryHarness;
  }
}

export function startSensoryHarness(config: Phaser.Types.Core.GameConfig) {
  const canvas = document.createElement("canvas");
  const gl = canvas.getContext("webgl2", { preserveDrawingBuffer: true, alpha: false });
  if (!gl) throw new Error("Sensory playtest requires WebGL2");
  const debugRenderer = gl.getExtension("WEBGL_debug_renderer_info");
  const renderer = {
    api: String(gl.getParameter(gl.VERSION)),
    device: String(gl.getParameter(debugRenderer?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER)),
  };

  let sceneCreated = false;
  let loopStopped = false;
  let frame = 0;
  let timeMs = 0;
  let fps = 1000 / DEFAULT_DT_MS;

  const harness: SensoryHarness = {
    get ready() {
      return loopStopped && sceneCreated;
    },
    stepFrames(count, dtMs = DEFAULT_DT_MS) {
      if (!harness.ready) throw new Error("Sensory harness is still booting");
      if (!Number.isSafeInteger(count) || count < 0 || !Number.isFinite(dtMs) || dtMs <= 0) {
        throw new RangeError("Expected a nonnegative frame count and a positive finite delta");
      }
      for (let index = 0; index < count; index++) {
        timeMs += dtMs;
        fps = 1000 / dtMs;
        Object.assign(game.loop, {
          startTime: 0,
          now: timeMs,
          time: timeMs,
          lastTime: timeMs,
          delta: dtMs,
          rawDelta: dtMs,
          actualFps: fps,
          frame,
        });
        game.step(timeMs, dtMs);
        frame++;
        Object.assign(game.loop, { frame });
      }
    },
    setAction(action, pressed) {
      if (!harness.ready) throw new Error("Sensory harness is still booting");
      const keyCode = resolveKeyCode(action);
      if (!Number.isSafeInteger(keyCode) || keyCode <= 0 || keyCode > 255) {
        throw new RangeError(`Unsupported keyboard action: ${action}`);
      }
      const keyboardKey = keyboardCodes.get(keyCode);
      const letter = keyCode >= 65 && keyCode <= 90 ? String.fromCharCode(keyCode) : undefined;
      const event = new KeyboardEvent(pressed ? "keydown" : "keyup", {
        code: keyboardKey?.code ?? (letter ? `Key${letter}` : ""),
        key: keyboardKey?.key ?? letter?.toLowerCase() ?? "",
        bubbles: true,
        cancelable: true,
      });
      // Phaser's keyboard plugin reads the legacy keyCode and the event timestamp.
      Object.defineProperties(event, {
        keyCode: { value: keyCode },
        which: { value: keyCode },
        timeStamp: { value: timeMs },
      });
      window.dispatchEvent(event);
    },
    getState() {
      const scene = game.scene.getScenes(true).at(-1);
      const base = { sceneKey: scene?.sys.settings.key ?? null, fps, frame, timeMs, renderer };
      if (!(scene instanceof SensoryScene) || !scene.player?.body) {
        return { ...base, physicsBodyCount: 0, orphanNodes: 0, player: null };
      }
      const { bodies, staticBodies } = scene.physics.world;
      const physicsBodies = [...bodies, ...staticBodies];
      const { x, y, body } = scene.player;
      return {
        ...base,
        physicsBodyCount: physicsBodies.length,
        orphanNodes: physicsBodies.filter(({ gameObject }) => gameObject?.scene !== scene).length,
        player: {
          x,
          y,
          velocityX: body.velocity.x,
          velocityY: body.velocity.y,
          grounded: body.blocked.down,
          attacking: scene.isAttacking(timeMs),
          attacks: scene.attacks,
        },
      };
    },
  };
  window.__HARNESS__ = harness;

  const game = new Phaser.Game({
    ...config,
    type: Phaser.WEBGL,
    canvas,
    // The renderer accepts WebGL2, but Phaser 4.2.1 mistypes this config field.
    context: gl as unknown as CanvasRenderingContext2D,
    audio: { noAudio: true },
    render: { preserveDrawingBuffer: true },
    seed: ["sensory-playtest"],
    physics: { default: "arcade", arcade: { gravity: { x: 0, y: 1000 }, fixedStep: false } },
    scene: [new SensoryScene(() => {
      sceneCreated = true;
      const status = document.getElementById("status");
      if (status) status.textContent = "게임 준비 완료";
    })],
    callbacks: {
      postBoot(game) {
        // Phaser 4.2.1 starts TimeStep immediately after postBoot. Cancel its
        // first scheduled RAF in the same browser turn, before it can run.
        queueMicrotask(() => {
          game.loop.stop();
          loopStopped = true;
        });
      },
    },
  });
}
