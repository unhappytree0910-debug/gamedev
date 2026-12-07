---
name: gamedev-assets
description: Import, license, convert, and validate art, fonts, and audio for this gamedev project.
---

1. Read [the asset workflow](../../../docs/assets.md) and inspect `assets/packs.json`.
2. Keep editable sources and distribution files separate. Record the source, creator, license, and selection in the source catalog and distribution credits as applicable.
3. Update `assets/runtime.json` for sandbox assets. Apply the game's own recipe to new game projects.
4. Run `npm run assets:build`, `npm run assets:check`, and test the affected asset in both renderer paths as applicable.

## 에셋 유형별 생성

- 2D 픽셀 스프라이트·타일·VFX 요청에는 [`$pixel-asset-foundry`](../../../../.agents/skills/pixel-asset-foundry/SKILL.md)를 우선 호출한다. Pixelbolt는 절차형 JSON 레시피 제작에 사용한다.
- 비픽셀 일러스트·배경·포트레이트·고해상도 UI 요청에는 `generate_gpt_image26.py --mode hq-direct`로 최고 품질 원화를 요청하고 응답 PNG를 후처리 없이 저장한다.

Phaser 타깃에는 `--targets phaser4`를 지정한다. 듀얼 하네스의 `phaser4/public/assets/` 경로 또는 독립 프로젝트의 `public/assets/` 경로에 배치하고 Vite의 base URL로 불러온다.
