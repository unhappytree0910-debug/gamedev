---
name: gamedev-release
description: Build and verify a gamedev release, including subpath routing, budgets, credits, and rollback.
---

Follow the project's build and verification commands. For Phaser, run `npm run verify` and inspect `dist/`. For Afterlight, use the project's Web verification and inspect `build/web/`. Check the packaged assets, credits, release budgets and representative production route.

When deploying as requested, verify the destination and its audience, publish the verified build, test the actual URL with the intended base path, and keep the previous verified artifact available for rollback.
