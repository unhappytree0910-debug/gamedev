import Phaser from "phaser";
import { display } from "./display";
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
  ...display,
  scene: MainScene,
});
