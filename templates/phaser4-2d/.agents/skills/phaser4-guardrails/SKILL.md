---
name: phaser4-guardrails
description: Run deterministic Phaser 4 sensory playtests in offline Chromium with manual frames, scripted input, and WebGL2 captures.
---

# Deterministic Phaser 4 sensory playtests

Use the dedicated `sensory.html` entry point built with Vite’s sensory mode. The standard route retains Phaser's automatic loop. The starter's harness route uses a dedicated Arcade Physics scene to exercise movement, jumping, attacks, and rendering. When adapting the bridge to a game, connect the same harness interface to the gameplay scene and report its current entities.

## Browser interface

- Wait for `window.__HARNESS__?.ready === true` before sending input or advancing the simulation. In Phaser 4.2.1, scene `CREATE` fires after the loader and the scene's `create()` complete. The loop is stopped in a microtask after `postBoot`, before the first scheduled RAF fires.
- Call `stepFrames(count, dtMs = 16.6667)` with a nonnegative integer count and a positive finite delta. Frame zero is the state after creation and before the first update. Each step advances the simulation clock and calls `game.step(now, dtMs)`, including the render pass. The starter's Arcade world integrates the supplied delta.
- Use `setAction(action, pressed)` for `left`, `right`, `jump`, `attack`, or a key code such as `37` or `KeyX`. The bridge dispatches keyboard events with simulation timestamps.
- Use `getState()` for the active scene key, frame, simulation time, renderer, Arcade body count, and player position, velocity, grounding, and attack state. The orphan count covers Arcade bodies without a game object attached to the active scene. FPS is `1000 / dtMs`, a simulation rate.
- Drive scenario behavior from scene update times, deltas, or scene clocks. Wall-clock sources such as `Date.now()`, independent timers and Phaser 4.2's default tween clock need an explicit simulation-time adapter if they affect asserted state.

## Scenario and artifacts

Run `npm run test:sensory` from `templates/phaser4-2d` with the project dependencies already present. The runner serves the sensory build on a loopback port, verifies a SwiftShader WebGL2 context, and advances to each scenario checkpoint. The optional positional arguments are the scenario JSON and output directory. Give each custom run its own output directory.

- A scene snapshot, assertions and captures at frame N observe the state after N updates. Input changes at that checkpoint first take effect on frame N+1. Apply frame-zero inputs before the first step. `active_inputs` records the scenario actions held for the captured frame.
- A capture provides a `frame` and `label`. Use one to nine captures starting at frame 1. The canvas PNG uses the last manually rendered frame.
- An assertion provides a `frame`, `name`, dotted state `path`, `op` (`eq`, `lt`, or `gt`), and `value`. `dt_ms` optionally overrides the delta for the whole run.
- `telemetry.json` includes the maximum orphan count and minimum simulation FPS observed at checkpoints, the assertion results, and browser errors and warnings. Console errors, uncaught page errors, WebGL context loss, failed assertions, and a nonzero orphan count cause a nonzero exit. `frames_meta.json` maps numbered PNGs to their completed frames and input states. The shared Python stitcher writes `contact_sheet.png` from those frames.

Use project-local Playwright and its installed Chromium. Set `PLAYWRIGHT_CHROMIUM_EXECUTABLE` to use a system Chromium, and `PYTHON_BIN` to select Python with Pillow.
