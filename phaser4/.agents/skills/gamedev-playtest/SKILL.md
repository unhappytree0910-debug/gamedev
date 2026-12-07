---
name: gamedev-playtest
description: Check gamedev gameplay, renderer parity, mobile input, accessibility, and performance.
---

Choose the commands and device coverage in [the QA guide](../../../docs/quality.md). Use `game-playtest` for the shared Web playtest when it is available.

For the harness, verify startup and input feedback using keyboard and touch, the relevant Canvas or WebGL path, and the production subpath. For a new game, verify its own loop and any restart, settings, or saved state it supports. Record the build, browser, viewport, renderer and inputs. Record physical device results separately.
