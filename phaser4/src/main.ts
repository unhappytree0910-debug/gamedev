import Phaser from "phaser";
import "./style.css";

class SmokeScene extends Phaser.Scene {
  create() {
    const status = document.getElementById("status");
    if (!status) throw new Error("Missing smoke status element");

    const marker = this.add.rectangle(160, 90, 32, 32, 0x74c9ec);
    let active = false;
    const toggle = () => {
      active = !active;
      marker.setFillStyle(active ? 0x83db9c : 0x74c9ec);
      status.textContent = active ? "입력 확인" : "게임 준비 완료";
    };
    this.input.on("pointerdown", toggle);
    this.input.keyboard?.on("keydown-SPACE", (event: KeyboardEvent) => {
      if (!event.repeat) toggle();
    });
    status.textContent = "게임 준비 완료";
  }
}

const renderer = new URLSearchParams(location.search).get("renderer");
const game = new Phaser.Game({
  type: renderer === "canvas" ? Phaser.CANVAS : Phaser.AUTO,
  parent: "game",
  backgroundColor: "#182235",
  pixelArt: true,
  scale: {
    mode: Phaser.Scale.FIT,
    autoCenter: Phaser.Scale.CENTER_BOTH,
    width: 320,
    height: 180,
  },
  scene: SmokeScene,
});

if (import.meta.hot) import.meta.hot.dispose(() => game.destroy(true));
