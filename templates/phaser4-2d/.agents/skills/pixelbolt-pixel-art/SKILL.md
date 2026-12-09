---
name: pixelbolt-pixel-art
description: Query the local Pixelbolt checkout for pixel-art asset guidance.
---

```sh
python3 .agents/skills/pixelbolt-pixel-art/scripts/pb_query.py --help
```

The wrapper locates `vendor/pixelbolt-pixel-art` under the harness root. For a standalone game project, set `GAMEDEV_ROOT` to the harness checkout or `PIXELBOLT_ROOT` directly to the vendor checkout. Use the vendor CLI's help to select the query arguments, then apply results to the project's asset recipe.
