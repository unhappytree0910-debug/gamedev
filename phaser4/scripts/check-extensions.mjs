import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { Room, Server } from "@colyseus/core";
import { Client } from "@colyseus/sdk";
import { WebSocketTransport } from "@colyseus/ws-transport";
import EasyStar from "easystarjs";
import { sfxr } from "jsfxr";
import navmesh from "navmesh";

const creator = fileURLToPath(new URL("../node_modules/@phaserjs/create-game/main.js", import.meta.url));
assert.match(execFileSync(process.execPath, [creator, "--version"], { encoding: "utf8" }), /v1\.3\.2/);

const pathfinder = new EasyStar.js();
pathfinder.setGrid([[0, 1, 0], [0, 0, 0]]);
pathfinder.setAcceptableTiles([0]);
pathfinder.enableSync();
let gridPath;
pathfinder.findPath(0, 0, 2, 0, (path) => { gridPath = path; });
pathfinder.calculate();
assert.equal(gridPath?.length, 5);
assert.deepEqual(gridPath.at(-1), { x: 2, y: 0 });

const mesh = new navmesh.NavMesh([
  [{ x: 0, y: 0 }, { x: 5, y: 0 }, { x: 5, y: 5 }, { x: 0, y: 5 }],
  [{ x: 5, y: 0 }, { x: 10, y: 0 }, { x: 10, y: 5 }, { x: 5, y: 5 }],
]);
const meshPath = mesh.findPath({ x: 2, y: 2 }, { x: 8, y: 2 });
assert.deepEqual([meshPath?.at(-1).x, meshPath?.at(-1).y], [8, 2]);
mesh.destroy();

const wav = sfxr.toWave(sfxr.generate("pickupCoin"));
const wavBytes = Buffer.from(wav.dataURI.split(",")[1], "base64");
assert.equal(wavBytes.subarray(0, 4).toString(), "RIFF");
assert.equal(wavBytes.subarray(8, 12).toString(), "WAVE");

class EchoRoom extends Room {
  onCreate() {
    this.onMessage("echo", (client, payload) => client.send("echo", payload));
  }
}

const transport = new WebSocketTransport();
const server = new Server({ transport, greet: false, gracefullyShutdown: false });
server.define("smoke", EchoRoom);

try {
  await server.listen(0, "127.0.0.1");
  const { port } = transport.server.address();
  const room = await new Client(`ws://127.0.0.1:${port}`).joinOrCreate("smoke");
  try {
    const { promise, resolve } = Promise.withResolvers();
    room.onMessage("echo", resolve);
    room.send("echo", { ok: true });
    const timeout = new Promise((_, reject) => {
      setTimeout(() => reject(new Error("Colyseus echo timed out")), 3_000).unref();
    });
    assert.deepEqual(await Promise.race([promise, timeout]), { ok: true });
  } finally {
    await room.leave();
  }
} finally {
  await server.gracefullyShutdown(false);
}

console.log("Phaser CLI, EasyStar, NavMesh, Jsfxr WAV and Colyseus loopback passed.");
