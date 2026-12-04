import Phaser from "phaser";
import RexUIPlugin from "phaser4-rex-plugins/templates/ui/ui-plugin.js";

new Phaser.Game({
  type: Phaser.CANVAS,
  parent: "rex",
  width: 320,
  height: 180,
  plugins: { scene: [{ key: "rexUI", plugin: RexUIPlugin, mapping: "rexUI" }] },
  scene: {
    create() {
      const status = document.querySelector("#status");
      const button = this.rexUI.add.label({
        x: 160,
        y: 90,
        background: this.rexUI.add.roundRectangle(0, 0, 1, 1, 8, 0x336655),
        text: this.add.text(0, 0, "RexUI"),
        space: { left: 16, right: 16, top: 12, bottom: 12 },
      });
      button.layout().setInteractive().on("pointerdown", () => { status.textContent = "RexUI clicked"; });
      status.textContent = "RexUI ready";
    },
  },
});
