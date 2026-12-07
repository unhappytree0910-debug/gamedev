# Godot 픽셀 게임 작업 지침

- 새 작업은 이 프로젝트의 `project.godot`을 기준으로 시작한다. [공통 픽셀아트 하네스 스킬](.agents/skills/godot-pixel-harness/SKILL.md)과 [개발 안내](README.md)를 따른다.
- 씬·입력·저장에는 [Godot 개발 스킬](.agents/skills/godot-game-development/SKILL.md), 플레이어 화면에는 [UI 작업 스킬](.agents/skills/game-ui-composition/SKILL.md)을 사용한다.
- 핵심 플레이를 정하면 [아트 방향서](design/art-direction.md)와 [대표 장면 검토](design/representative-scene.md)를 작성한다. 사용자 확인이 필요한 시각 방향은 대표 화면으로 승인받고 모션·효과의 기준으로 삼는다.
- 테스트용 캐릭터와 장면을 새 게임의 첫 플레이 가능한 흐름으로 교체한다. 편집 원본과 생성 자산을 함께 버전 관리하고, 실제 씬을 실행해 입력에서 결과까지 검증한다. 시각 기준 갱신은 렌더 차이 확인 후 진행한다.
- 변경한 범위에 맞춰 `make test`, `make visual`, `make verify`를 사용한다. Steam 실기기와 자동 검사에서 확인한 항목을 기록한다.
- 픽셀 에셋은 [`$pixel-asset-foundry`](.agents/skills/pixel-asset-foundry/SKILL.md)를 우선 사용한다. 비픽셀 고해상도 원화는 같은 스킬의 `hq-direct`로 요청해 응답 PNG를 그대로 저장한다.
- 에셋 반입·검수·출시는 [gamedev-assets](.agents/skills/gamedev-assets/SKILL.md), [gamedev-playtest](.agents/skills/gamedev-playtest/SKILL.md), [gamedev-release](.agents/skills/gamedev-release/SKILL.md)를 따른다.
- Godot 코드·씬·실행의 우선 규칙은 [GDScript 가드레일](.agents/skills/godot4-gdscript-guardrails/SKILL.md), [씬·리소스 무결성](.agents/skills/godot-scene-resource-safety/SKILL.md), [헤드리스 실행](.agents/skills/godot-headless-playtest/SKILL.md)에서 확인한다.
