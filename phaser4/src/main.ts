import "@fontsource-variable/noto-sans-kr";
import Phaser from "phaser";
import { type Direction, field, MainScene, type View } from "./MainScene";
import { readSoundPreference, saveSoundPreference } from "./settings";
import { duration } from "./ui/motion";
import "./style.css";

function element<T extends HTMLElement>(id: string) {
  const node = document.querySelector<T>(`#${id}`);
  if (!node) throw new Error(`The game is missing #${id}.`);
  return node;
}

const gameArea = element<HTMLElement>("game");
const score = element<HTMLElement>("score");
const status = element<HTMLElement>("status");
const title = element<HTMLElement>("challenge-title");
const briefing = element<HTMLElement>("briefing");
const progress = element<HTMLProgressElement>("loading");
const meter = element<HTMLElement>("relic-meter");
const pause = element<HTMLButtonElement>("pause");
const start = element<HTMLButtonElement>("start");
const dialog = element<HTMLDialogElement>("pause-dialog");
const resume = element<HTMLButtonElement>("resume");
const pauseScore = element<HTMLElement>("pause-score");
const soundButtons = [element<HTMLButtonElement>("sound"), element<HTMLButtonElement>("pause-sound")];
const directions = [...document.querySelectorAll<HTMLButtonElement>("[data-direction]")];
const motion = matchMedia("(prefers-reduced-motion: reduce)");

const messages: Record<View, readonly [string, string]> = {
  loading: ["탐사 준비", "게임 에셋을 불러오는 중입니다."],
  ready: ["탐사 준비", "벽 사이를 이동해 푸른 유물 세 개를 모으세요."],
  playing: ["탐사 중", "푸른 유물을 모두 모으세요."],
  paused: ["탐사 중", "게임을 일시정지했습니다."],
  complete: ["탐사 완료", "유물을 모두 모았습니다."],
  error: ["탐사 불가", "게임 에셋을 불러오지 못했습니다. 페이지를 새로고침해 주세요."],
};
const keyboard = new Map<string, Direction>([
  ["ArrowUp", "up"], ["w", "up"], ["ArrowDown", "down"], ["s", "down"],
  ["ArrowLeft", "left"], ["a", "left"], ["ArrowRight", "right"], ["d", "right"],
]);
let view: View = "loading";
let soundEnabled = readSoundPreference();
let lastFocus: HTMLElement | null = null;
let entrance: Animation | undefined;

function updateScore(value: number, total: number) {
  score.textContent = pauseScore.textContent = `${value} / ${total}`;
  if (meter.children.length !== total) {
    meter.replaceChildren(...Array.from({ length: total }, () => document.createElement("span")));
  }
  Array.from(meter.children).forEach((part, index) => { part.toggleAttribute("data-filled", index < value); });
}

function updateView(next: View) {
  const previous = view;
  if (next === "paused") {
    const active = document.activeElement;
    lastFocus = active instanceof HTMLElement && active !== document.body ? active : gameArea;
  }
  view = next;
  gameArea.setAttribute("aria-busy", String(view === "loading"));
  gameArea.tabIndex = view === "playing" ? 0 : -1;
  briefing.classList.toggle("briefing-offscreen", view === "playing" || view === "paused");
  briefing.classList.toggle("briefing-complete", view === "complete");
  title.hidden = view === "playing" || view === "paused";
  [title.textContent, status.textContent] = messages[view];
  progress.hidden = view !== "loading";
  start.hidden = view !== "ready" && view !== "complete";
  start.textContent = view === "complete" ? "다시 시작" : "시작";
  pause.hidden = view !== "playing" && view !== "paused";
  for (const button of directions) button.disabled = view !== "playing";

  if (view === "paused") {
    dialog.classList.toggle("pause-on-right", scene.playerOnLeft);
    dialog.showModal();
    resume.focus({ preventScroll: true });
    if (!motion.matches) {
      const offset = getComputedStyle(dialog).getPropertyValue("--ui-dialog-offset").trim();
      entrance = dialog.animate(
        [{ opacity: 0, transform: `translateY(${offset})` }, { opacity: 1, transform: "none" }],
        { duration: duration("dialog-enter"), easing: "cubic-bezier(.2,.72,.25,1)" },
      );
    }
  } else if (previous === "paused") {
    entrance?.cancel();
    entrance = undefined;
    dialog.close();
    (lastFocus?.isConnected ? lastFocus : gameArea).focus({ preventScroll: true });
    lastFocus = null;
  } else if (view === "playing" && !document.hidden) {
    gameArea.focus({ preventScroll: true });
  } else if (view === "complete") {
    start.focus({ preventScroll: true });
  }
}

const scene = new MainScene({
  onProgress: (value) => { progress.value = value; },
  onScore: updateScore,
  onView: updateView,
});

const game = new Phaser.Game({
  type: new URLSearchParams(location.search).get("renderer") === "canvas" ? Phaser.CANVAS : Phaser.AUTO,
  parent: gameArea,
  transparent: true,
  pixelArt: true,
  scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH, ...field },
  scene,
});

function showSoundSetting() {
  game.sound?.setMute(!soundEnabled);
  for (const button of soundButtons) {
    button.textContent = soundEnabled ? "사운드 켜짐" : "사운드 꺼짐";
    button.setAttribute("aria-pressed", String(soundEnabled));
  }
}
game.events.once(Phaser.Core.Events.READY, showSoundSetting);

const events = new AbortController();
const { signal } = events;
start.addEventListener("click", () => scene.start(), { signal });
pause.addEventListener("click", () => scene.pause(), { signal });
resume.addEventListener("click", () => scene.resume(), { signal });
element("close-pause").addEventListener("click", () => scene.resume(), { signal });
dialog.addEventListener("cancel", (event) => {
  event.preventDefault();
  scene.resume();
}, { signal });
for (const button of soundButtons) {
  button.addEventListener("click", () => {
    soundEnabled = !soundEnabled;
    saveSoundPreference(soundEnabled);
    showSoundSetting();
  }, { signal });
}
for (const button of directions) {
  button.addEventListener("click", () => scene.move(button.dataset.direction as Direction), { signal });
}
motion.addEventListener("change", () => {
  if (motion.matches) {
    entrance?.cancel();
    scene.clearEffects();
  }
}, { signal });
document.addEventListener("visibilitychange", () => {
  if (document.hidden) scene.pause();
}, { signal });
window.addEventListener("keydown", (event) => {
  if (event.altKey || event.ctrlKey || event.metaKey || event.isComposing) return;
  if (event.key === "Escape" && (view === "playing" || view === "paused")) {
    event.preventDefault();
    if (!event.repeat) {
      if (view === "playing") scene.pause();
      else scene.resume();
    }
    return;
  }
  const direction = keyboard.get(event.key) ?? keyboard.get(event.key.toLowerCase());
  if (!direction || view !== "playing") return;
  event.preventDefault();
  if (!event.repeat) scene.move(direction);
}, { signal });

if (import.meta.hot) {
  import.meta.hot.dispose(() => {
    events.abort();
    entrance?.cancel();
    if (dialog.open) dialog.close();
    game.destroy(true);
  });
}
