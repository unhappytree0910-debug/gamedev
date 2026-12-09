import Phaser from "phaser";
import "./style.css";

class MainScene extends Phaser.Scene {
  create() {
    const status = document.getElementById("status");
    if (status) status.textContent = "게임 준비 완료";
  }
}

new Phaser.Game({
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
});
