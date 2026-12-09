---
name: gamedev-juice-and-vfx
description: Add responsive motion, particles, and visual feedback to gameplay and UI actions.
---

1. Tie each effect to a specific event and decide which result the player needs to notice first. Reuse existing timing and rendering patterns.
2. Set limits for repeated effects and clean them up with their scene or state. Provide reduced-motion feedback without losing information.
3. Verify cancellation, rapid input, layered effects and frame timing on the target devices.
