---
name: godot-game-development
description: Use to design Godot gameplay architecture, scene ownership and state boundaries when a feature spans subsystems. Skip for isolated parser checks, resource wiring, input, VFX, audio, persistence or release work with a dedicated skill.
---

# Godot 게임 개발

대상 프로젝트의 실행 씬과 엔진 버전을 확인한다. 씬과 노드가 수명 주기와 엔진 호출을 소유하게 한다. 전투 상태, UI에 전달할 이벤트와 재진입·재시작 시 초기화 책임을 먼저 정한다. 입력에서 결과까지 실행할 수 있는 작은 씬에서 기능을 연결한다.

| 주 작업 | 상세 기준 |
| --- | --- |
| 스크립트 작성과 호환성 | [godot4-gdscript-guardrails](../godot4-gdscript-guardrails/SKILL.md) |
| 씬·리소스 참조 | [godot-scene-resource-safety](../godot-scene-resource-safety/SKILL.md) |
| 입력과 카메라 | [godot-input-viewport](../godot-input-viewport/SKILL.md) |
| 오디오와 시각 효과 | [godot-audio](../godot-audio/SKILL.md), [godot-vfx-shaders](../godot-vfx-shaders/SKILL.md) |
| 밸런스와 저장 | [godot-data-save](../godot-data-save/SKILL.md) |
| 헤드리스와 플레이 검수 | [godot-headless-playtest](../godot-headless-playtest/SKILL.md), [gamedev-playtest](../gamedev-playtest/SKILL.md) |
| 화면 구조 | [game-ui-composition](../game-ui-composition/SKILL.md) |
| 에셋 반입과 출시 | [gamedev-assets](../gamedev-assets/SKILL.md), [gamedev-release](../gamedev-release/SKILL.md) |

픽셀 원화 생성·가공과 비픽셀 고해상도 원화는 [pixel-asset-foundry](../pixel-asset-foundry/SKILL.md)를 따른다. 픽셀 배율·임포트 규격과 캡처 기준은 픽셀 스타터의 `$godot-pixel-harness`를 사용한다.
