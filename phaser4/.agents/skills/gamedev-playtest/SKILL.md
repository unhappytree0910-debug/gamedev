---
name: gamedev-playtest
description: Check gamedev gameplay, renderer parity, mobile input, accessibility, and performance.
---

Choose the commands and device coverage in [the QA guide](../../../docs/quality.md). Start with the affected interaction, viewport, and renderer. Use `game-playtest` when the change needs a shared Web playtest and the skill is available.

Passing automated assertions count as coverage for completion, restart, and mute persistence on the configurations they exercise. Use manual play for changed interactions and visual judgments such as readability, alignment, and animation. Exercise the affected Canvas or WebGL path. Use the full verification matrix for releases and changes to browsers, renderers, or mobile input. Record the build, browser, viewport, renderer, inputs, and whether each check was automated or manual. Record physical device results separately.
