import Phaser from "phaser";

export class SensoryScene extends Phaser.Scene {
  player!: Phaser.Physics.Arcade.Image;
  attacks = 0;

  private attackUntil = 0;
  private keys!: {
    left: Phaser.Input.Keyboard.Key;
    right: Phaser.Input.Keyboard.Key;
    jump: Phaser.Input.Keyboard.Key;
    attack: Phaser.Input.Keyboard.Key;
  };

  constructor(private readonly onCreated: () => void) {
    super("SensoryScene");
  }

  init() {
    this.events.once(Phaser.Scenes.Events.CREATE, this.onCreated);
  }

  create() {
    this.attacks = 0;
    this.attackUntil = 0;

    for (let x = 0; x < 960; x += 48) {
      this.add.rectangle(x, 222, 1, 444, 0x24354e);
    }
    for (let y = 0; y < 444; y += 48) {
      this.add.rectangle(480, y, 960, 1, 0x24354e);
    }

    const floor = this.add.rectangle(480, 492, 960, 96, 0x314862);
    this.add.rectangle(480, 446, 960, 4, 0x6a9ca4);
    this.physics.add.existing(floor, true);

    this.player = this.physics.add.image(160, 424, "__WHITE").setDisplaySize(36, 40);
    this.player.setTint(0x6ee7ca).setCollideWorldBounds(true);
    this.physics.add.collider(this.player, floor);

    const keyboard = this.input.keyboard;
    if (!keyboard) throw new Error("Sensory scene requires keyboard input");
    this.keys = {
      left: keyboard.addKey("LEFT"),
      right: keyboard.addKey("RIGHT"),
      jump: keyboard.addKey("SPACE"),
      attack: keyboard.addKey("X"),
    };
  }

  update(time: number) {
    const { left, right, jump, attack } = this.keys;
    this.player.setVelocityX(240 * (Number(right.isDown) - Number(left.isDown)));

    if (Phaser.Input.Keyboard.JustDown(jump) && this.player.body?.blocked.down) {
      this.player.setVelocityY(-440);
    }
    if (Phaser.Input.Keyboard.JustDown(attack)) {
      this.attacks++;
      this.attackUntil = time + 200;
    }
    this.player.setTint(this.isAttacking(time) ? 0xffac5e : 0x6ee7ca);
  }

  isAttacking(time: number) {
    return time < this.attackUntil;
  }
}
