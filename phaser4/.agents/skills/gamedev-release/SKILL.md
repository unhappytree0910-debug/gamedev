---
name: gamedev-release
description: Build and verify a gamedev web release, including subpath routing, budgets, credits, and rollback.
---

Read [the deployment guide](../../../docs/quality.md). Run lint, build, transfer budget, and browser checks. Inspect the contents of `dist/`, asset credits, and the representative production route.

When deploying as requested, verify the destination and its audience, publish the verified build, test the actual URL with the intended base path, and keep the previous verified artifact available for rollback.
