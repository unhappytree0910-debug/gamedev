---
name: gamedev-assets
description: Import, license, convert, and validate art, fonts, and audio for a game.
---

1. Read the target project's asset guide and manifest. In the Phaser sample, start with `docs/assets.md` and `assets/packs.json`. In Afterlight, start with `assets/README.md`.
2. Keep editable sources and distribution files separate. Record the source, creator, license, and selection in the source catalog and distribution credits as applicable.
3. Apply the game's asset recipe and preserve its resource paths. For Phaser sandbox assets, update `assets/runtime.json` and run `npm run assets:build` and `npm run assets:check`.
4. Reimport or rebuild the affected assets and test them in the running game with the renderers and display sizes the project supports.

## 2D 아트 계약

[기본 프리셋](../../../contracts/default-pixel-2d.contract.json)을 프로젝트의 `art.contract.json`으로 가져와 네이티브 뷰포트, PPU, 팔레트, 알파 모드와 허용치를 확정한다. `routing`의 카테고리 매핑을 따라 Pixelbolt 레시피 또는 [Foundry 프로바이더 어댑터](../../pipeline/pixel-asset-foundry/SKILL.md)로 에셋을 생성한다. 두 경로의 픽셀 결과 모두 같은 계약으로 검사한다.

```sh
python core/validators/validate_art.py sprite-sheet.png --contract art.contract.json \
  --frames 4 --json-out sprite-sheet.qa.json
python core/validators/validate_audio.py effect.wav --category sfx --json-out effect.qa.json
```

`--frames`는 동일한 폭으로 나란히 놓인 애니메이션 셀의 수다. 미리보기에서 접지와 정수 배율을 확인하고, 검사에 통과한 에셋을 엔진에 반입한다. [오디오 검증](../gamedev-audio/SKILL.md)
