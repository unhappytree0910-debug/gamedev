---
name: gamedev-assets
description: Import, license, convert, and validate art, fonts, and audio for this gamedev project.
---

1. Read [the asset workflow](../../../docs/assets.md) and inspect `assets/packs.json`.
2. Keep editable sources and distribution files separate. Record the source, creator, license, and selection in the source catalog and distribution credits as applicable.
3. Update `assets/runtime.json` for sandbox assets. Apply the game's own recipe to new game projects.
4. Run `npm run assets:build`, `npm run assets:check`, and test the affected asset in both renderer paths as applicable.
