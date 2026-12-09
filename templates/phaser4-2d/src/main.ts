import Phaser from "phaser";
import "./style.css";

class MainScene extends Phaser.Scene {
  create() {
    const status = document.getElementById("status");
    if (status) status.textContent = "게임 준비 완료";
  }
}

const config: Phaser.Types.Core.GameConfig = {
  type: Phaser.AUTO,
  parent: "game",
  backgroundColor: "#182235",
  scale: {
    mode: Phaser.Scale.FIT,
    autoCenter: Phaser.Scale.CENTER_BOTH,
    width: 960,
    height: 540,
  },
  scene: MainScene,
};

if (new URLSearchParams(window.location.search).get("harness") === "1") {
  import("./sensoryHarness").then(({ startSensoryHarness }) => startSensoryHarness(config));
} else {
  new Phaser.Game(config);
}
