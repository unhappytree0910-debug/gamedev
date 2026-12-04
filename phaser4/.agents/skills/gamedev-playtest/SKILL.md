---
name: gamedev-playtest
description: Check gamedev gameplay, renderer parity, mobile input, accessibility, and performance.
---

Use [the QA guide](../../../docs/quality.md) for test scope, device coverage, and performance measurements. Run `npm test` for local smoke checks and `npm run test:browsers` for Firefox, WebKit, and Chromium mobile profiles as applicable.

Exercise one complete play loop with keyboard and touch. Check pause and focus recovery, mute settings, rotation, narrow layout, motion preferences, and status readability. Record browser profiles and actual device results separately. Report asset and memory measurements with the scene and device.

For P0 hierarchy, a modal flow, or a new layout, use `game-ui-composition` for design choices and the Figma handoff. Use this skill for the runtime test pass and record the browser, viewport, renderer and inputs in the evidence.
