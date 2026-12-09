---
name: gamedev-assets
description: Import, license, convert, and validate art, fonts, and audio for a game.
---

1. Read the target project's asset guide and manifest. In the Phaser sample, start with `docs/assets.md` and `assets/packs.json`. In Afterlight, start with `assets/README.md`.
2. Keep editable sources and distribution files separate. Record the source, creator, license, and selection in the source catalog and distribution credits as applicable.
3. Apply the game's asset recipe and preserve its resource paths. For Phaser sandbox assets, update `assets/runtime.json` and run `npm run assets:build` and `npm run assets:check`.
4. Reimport or rebuild the affected assets and test them in the running game with the renderers and display sizes the project supports.
