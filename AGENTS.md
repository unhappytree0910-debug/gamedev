# Gamedev 공통 작업 지침

- 공통 하네스는 `unhappytree0910-debug/gamedev`의 `codex/game-development-harness` 브랜치 루트에서 작업한다. 새 게임은 생성기가 출력한 폴더에서 작업한다. [작업공간·설치·검증](docs/workspace.md) · [Phaser 지침](phaser4/AGENTS.md)
- 기본 실행 모드는 `Autonomous`다. `Supervised`는 기반 정비와 Major 구도를 확정할 때, `Manual`은 주요 설계를 결정할 때 사용자의 확인을 받는다.
- 변경 범위에 맞는 스킬로 시작한다. UI 변경은 먼저 구도 범위를 분류한다. 기존 동작과 사용자 변경을 보존하고, 설계나 기준을 바꾼 근거를 해당 프로젝트 문서에 남긴다.
- 핵심 플레이가 정해지면 `design/art-direction.md`와 `design/representative-scene.md`를 작성한다. 확인이 필요한 시각 방향은 실제 화면을 검토한 뒤 모션·효과의 기준으로 삼는다. 품질 검사는 프로젝트의 잠금 버전과 CI를 사용하며 테스트 자산은 배포물에서 제외한다. [품질 검증](docs/quality-gates.md)
- 새 Steam용 픽셀 게임은 `bash tools/new-game.sh godot 이름 --pixel`로 생성한다. 새 환경의 도구는 `bash tools/setup-workspace.sh godot` 또는 `phaser4`로 준비한다.

## 스킬 선택

- 루트에서 Godot 작업을 할 때는 주제에 맞는 루트 `gamedev-*` 공통 규칙과 Godot 전용 `godot-*` 스킬을 조합한다. GDScript에는 `godot4-gdscript-guardrails`를 적용한다.
- `phaser4/` 작업은 그 폴더의 [라우팅 표](phaser4/AGENTS.md)에서 Phaser 전용 `phaser4-*`를 선택하고 루트의 `gamedev-*` 공통 규칙을 함께 적용한다. 엔진 전용 선택은 해당 작업 폴더의 지침을 따른다.
- 기본 `rg`는 대량 에셋, Pixelbolt 번들 참고 자료, Phaser API 아카이브와 검증 증거를 제외한다. 필요한 참고 자료는 링크나 정확한 경로로 연다. [검색 정책](docs/workspace.md#검색-범위)

| 작업 | 핵심 트리거와 스킬 |
| --- | --- |
| 씬·리소스 수정 | `.tscn`·`.tres`와 ID·UID 변경 → [godot-scene-resource-safety](.agents/skills/godot-scene-resource-safety/SKILL.md) |
| 코드 작성 | GDScript 문법·타입·API → [godot4-gdscript-guardrails](.agents/skills/godot4-gdscript-guardrails/SKILL.md). 소유권과 시스템 연결 → [godot-game-development](.agents/skills/godot-game-development/SKILL.md) |
| 입력·뷰포트 | [gamedev-pixel-and-viewport](.agents/skills/gamedev-pixel-and-viewport/SKILL.md) + [godot-input-viewport](.agents/skills/godot-input-viewport/SKILL.md) |
| 테스트·검증 | 대표 플레이 검수 → [gamedev-playtest](.agents/skills/gamedev-playtest/SKILL.md). 헤드리스 실행·로그 → [godot-headless-playtest](.agents/skills/godot-headless-playtest/SKILL.md) |
| UI·픽셀아트 | 화면 구도 → [game-ui-composition](.agents/skills/game-ui-composition/SKILL.md). 픽셀 배율·기준 캡처 → [godot-pixel-harness](.agents/skills/godot-pixel-harness/SKILL.md) |
| 에셋 | 픽셀 원화 생성·변환과 비픽셀 원본 저장(`hq-direct`) → [pixel-asset-foundry](.agents/skills/pixel-asset-foundry/SKILL.md). 절차형 픽셀 → [Pixelbolt](.agents/skills/pixelbolt-pixel-art/SKILL.md). 가져오기·라이선스 → [gamedev-assets](.agents/skills/gamedev-assets/SKILL.md) |
| 오디오 | [gamedev-audio](.agents/skills/gamedev-audio/SKILL.md) + [godot-audio](.agents/skills/godot-audio/SKILL.md) |
| VFX | [gamedev-juice-and-vfx](.agents/skills/gamedev-juice-and-vfx/SKILL.md) + [godot-vfx-shaders](.agents/skills/godot-vfx-shaders/SKILL.md) |
| 밸런스·세이브 | [gamedev-data-and-save](.agents/skills/gamedev-data-and-save/SKILL.md) + [godot-data-save](.agents/skills/godot-data-save/SKILL.md) |
| 릴리스 | 빌드 승인·배포·롤백 → [gamedev-release](.agents/skills/gamedev-release/SKILL.md) |
