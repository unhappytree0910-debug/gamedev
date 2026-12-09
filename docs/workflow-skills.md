# 게임 개발 워크플로 스킬

## 기획과 세션 인수인계

Codex 프롬프트에 스킬 이름을 넣어 직접 호출한다. 각 단계가 필요할 때 쓴다.

| 호출 | 언제 쓰는가 | 결과 |
| --- | --- | --- |
| `$grill-me 전투에서 먼저 결정해야 할 규칙을 검토해줘` | 플레이 방식, 승리 조건, 핵심 화면처럼 이후 구현에 영향을 주는 결정이 남았을 때 | 질문과 추천을 하나씩 진행해 합의한 설계를 정리 |
| `$to-prd 위 합의로 첫 플레이 가능한 버전을 정리해줘` | 구현 범위에 합의했을 때 | 플레이어 목표, 첫 버전 범위, 완료 기준과 미결 사항을 `docs/prd/<주제>.md`에 기록 |
| `$handoff 다음 세션에서 패드 UI 검수를 이어갈 거야` | 채팅을 옮기거나 다른 사람이 이어서 작업할 때 | 확인된 상태, 남은 작업과 재개 위치를 `docs/handoffs/<날짜>-<주제>.md`에 기록 |

프로젝트에 문서 위치 규칙이 있거나 사용자가 저장 경로를 지정하면 그 위치를 사용한다. 이슈 게시가 필요하면 게시할 저장소와 대상을 요청에 포함한다.

## 설치 위치와 재설치

이 스킬은 Codex의 사용자 범위인 `~/.agents/skills`에 설치하며, 같은 Cloud 컴퓨터의 게임 프로젝트에서 사용할 수 있다. 다른 컴퓨터나 새 Cloud 환경에서는 공통 저장소 루트에서 다음 명령으로 다시 설치한다.

```sh
bash tools/install-workflow-skills.sh
```

설치 파일은 이 저장소에 포함되어 있다. 같은 내용을 다시 설치하면 기존 파일을 재사용하고, 파일 내용이 다르면 기존 설치를 보존한다. [번들 원본과 변경 사항](../tools/workflow-skills/SOURCES.md)

## 에셋 유형별 생성

- 2D 픽셀 스프라이트·타일·VFX 요청에는 [`$pixel-asset-foundry`](../.agents/skills/pixel-asset-foundry/SKILL.md)를 우선 호출한다. Pixelbolt는 절차형 JSON 레시피 제작에 사용한다.
- 비픽셀 일러스트·배경·포트레이트·고해상도 UI 요청에는 `generate_gpt_image26.py --mode hq-direct`로 최고 품질 원화를 요청하고 응답 PNG를 후처리 없이 저장한다.

## 프로젝트 스킬 라우팅

루트 `.agents/skills/`의 `gamedev-*`는 양쪽 엔진에서 사용하고 생성된 스타터에도 복사한다. Godot에는 같은 루트의 `godot-*`와 `godot4-gdscript-guardrails`를, Phaser에는 `phaser4/.agents/skills/`의 `phaser4-*` 5개를 조합한다. Phaser에서는 상위 디렉터리의 Godot 전용 스킬을 호출하지 않는다. [Phaser 가드레일 경로 표](../phaser4/AGENTS.md#공통-워크플로-스킬)

Phaser API와 상세 예제는 [API 목차](../phaser4/docs/api-ref/INDEX.md) 또는 가드레일의 `references/`에서 직접 연다. `docs/api-ref/`는 자동 로딩과 기본 `rg` 검색 대상에서 제외된다. [검색 범위와 직접 검색 방법](workspace.md#검색-범위)

| 스킬 | 호출 시점 |
| --- | --- |
| [gamedev-assets](../.agents/skills/gamedev-assets/SKILL.md) | 에셋 반입, 라이선스, 런타임 패키징 |
| [gamedev-playtest](../.agents/skills/gamedev-playtest/SKILL.md) | 대표 플레이, 입력과 플랫폼별 QA |
| [gamedev-release](../.agents/skills/gamedev-release/SKILL.md) | 배포 빌드 승인, 게시와 롤백 |
| [gamedev-pixel-and-viewport](../.agents/skills/gamedev-pixel-and-viewport/SKILL.md) | 픽셀 배율, 화면 안전 영역과 조작 |
| [gamedev-audio](../.agents/skills/gamedev-audio/SKILL.md) | 채널, 보이스 상한과 복귀 |
| [gamedev-juice-and-vfx](../.agents/skills/gamedev-juice-and-vfx/SKILL.md) | 타격 연출과 가독성 |
| [gamedev-data-and-save](../.agents/skills/gamedev-data-and-save/SKILL.md) | 밸런스 데이터, 저장 이관과 복구 |
| [godot4-gdscript-guardrails](../.agents/skills/godot4-gdscript-guardrails/SKILL.md) | GDScript 타입·문법·Godot 4 API |
| [godot-scene-resource-safety](../.agents/skills/godot-scene-resource-safety/SKILL.md) | 씬·리소스 직렬화, ID·UID 참조 |
| [godot-headless-playtest](../.agents/skills/godot-headless-playtest/SKILL.md) | Godot 파싱·임포트·자동 시뮬레이션과 로그 |
| [godot-audio](../.agents/skills/godot-audio/SKILL.md) | 오디오 버스·믹싱·재생 풀 |
| [godot-input-viewport](../.agents/skills/godot-input-viewport/SKILL.md) | 입력 매핑·뷰포트·카메라 |
| [godot-vfx-shaders](../.agents/skills/godot-vfx-shaders/SKILL.md) | 적중 연출·파티클·CanvasItem 셰이더 |
| [godot-data-save](../.agents/skills/godot-data-save/SKILL.md) | 밸런스 Resource·저장 검증·마이그레이션 |
