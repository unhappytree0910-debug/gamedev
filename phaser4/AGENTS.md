# Phaser 4 프로젝트 지침

- 사용자에게 한국어로 설명한다. 엔진과 개발 도구의 버전은 package.json과 package-lock.json을 기준으로 삼는다.
- 설치 버전의 Phaser 타입과 공식 문서로 API를 확인한다. v4.2.1 업스트림 자료에서 추출한 가드레일은 변경 범위에 맞게 선택한다. 옵션표와 일반 예제는 [API 목차](docs/api-ref/INDEX.md)에서 찾는다.
- 엔진 진입점은 `src/main.ts`다. 스모크 씬은 엔진 부팅과 입력 반응을 확인한다. 새 게임에서는 규칙과 렌더링을 분리한다.
- 기능 참고용 Phaser 공식 예제는 .tooling/references/phaser-examples/public/src에 있다. 예제의 API를 설치된 Phaser 버전의 타입과 대조한다.
- 에셋을 반입하거나 변환할 때 docs/assets.md에 따라 편집 원본, 런타임 출력, 크레딧을 함께 관리한다.
- Cloud 도구 설치와 선택형 플랫폼 도구는 docs/toolchain.md를 따른다.

## 게임 UI 작업

- 시각 변경은 `$game-ui-composition`을 사용한다.
- 2D 픽셀 스프라이트·타일·VFX 요청에는 [`$pixel-asset-foundry`](../.agents/skills/pixel-asset-foundry/SKILL.md)를 우선 호출한다. Pixelbolt는 절차형 JSON 레시피 제작에 사용한다.
- 비픽셀 일러스트·배경·포트레이트·고해상도 UI 요청에는 `generate_gpt_image26.py --mode hq-direct`로 최고 품질 원화를 요청하고 응답 PNG를 후처리 없이 저장한다.
- DOM 입력과 HUD를 쓰는 경우 키보드·터치·포커스를 같은 게임 상태에 연결한다. 기존 렌더러와 런타임 의존성을 우선 재사용한다.

## 공통 워크플로 스킬

Phaser 구현에는 아래 다섯 `phaser4-*` 엔진 스킬과 하네스 루트의 `gamedev-*` 공통 규칙만 조합한다. 상위 지침에서 Godot 스킬을 발견해도 Phaser 작업에서는 `godot-*`나 `godot4-gdscript-guardrails`를 호출하지 않는다. UI·에셋 제작에는 위에 명시된 공통 제작 스킬을 쓴다.

옵션표나 예제가 필요하면 [API 목차](docs/api-ref/INDEX.md)에서 주제 파일을 직접 연다. 루트 `.rgignore`는 일반 검색에서 API 아카이브와 대량 에셋을 제외한다. Phaser 소스와 테스트는 기본 검색에 포함된다.

| 변경 범위 | Phaser 스킬 |
| --- | --- |
| 버전 호환성·v3 이관 | [호환성](.agents/skills/phaser4-guardrails/SKILL.md) |
| 부팅·씬 전환·로딩·수명 | [씬과 수명](.agents/skills/phaser4-lifecycle-scenes/SKILL.md) |
| 필터·스프라이트·파티클 | [렌더링과 VFX](.agents/skills/phaser4-rendering-vfx/SKILL.md) |
| 바디·충돌·물리 스텝 | [물리](.agents/skills/phaser4-physics/SKILL.md) |
| 카메라·타일·화면 크기·입력 | [월드와 입력](.agents/skills/phaser4-world-viewport-input/SKILL.md) |

| 작업 | 저장소 루트 기준 | `phaser4/` 기준 |
| --- | --- | --- |
| 에셋 반입·라이선스 | `.agents/skills/gamedev-assets/SKILL.md` | [../.agents/skills/gamedev-assets/SKILL.md](../.agents/skills/gamedev-assets/SKILL.md) |
| 플레이 검수 | `.agents/skills/gamedev-playtest/SKILL.md` | [../.agents/skills/gamedev-playtest/SKILL.md](../.agents/skills/gamedev-playtest/SKILL.md) |
| 릴리스·롤백 | `.agents/skills/gamedev-release/SKILL.md` | [../.agents/skills/gamedev-release/SKILL.md](../.agents/skills/gamedev-release/SKILL.md) |

공통 기능 규칙은 [픽셀·뷰포트](../.agents/skills/gamedev-pixel-and-viewport/SKILL.md), [오디오](../.agents/skills/gamedev-audio/SKILL.md), [타격 연출](../.agents/skills/gamedev-juice-and-vfx/SKILL.md), [데이터·저장](../.agents/skills/gamedev-data-and-save/SKILL.md)을 따른다.
