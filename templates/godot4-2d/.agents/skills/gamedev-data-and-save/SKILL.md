---
name: gamedev-data-and-save
description: Manage game data, persisted settings, save formats, and migrations.
---

1. Keep game state separate from rendering and give persisted data an explicit schema version.
2. Validate saves before applying them. Test defaults, migration from supported versions, malformed data and recovery after a failed write.
3. Verify that save and restore preserve progress and preferences through restart and that session-only state is reset where intended.
