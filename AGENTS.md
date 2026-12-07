# Gamedev 공통 작업 지침

- 공통 하네스 작업은 `unhappytree0910-debug/gamedev` 저장소의 `codex/game-development-harness` 브랜치를 체크아웃한 루트에서 시작한다. 새 게임은 생성기가 출력한 프로젝트 폴더에서 작업한다. [체크아웃과 첫 검증](docs/workspace.md)
- 사용자 지정이 없으면 `Autonomous`로 조사, 설계, 구현, 검증까지 진행한다. `Supervised`는 기반 정비와 Major 구도 확정 시점, `Manual`은 주요 설계 결정마다 사용자 확인을 받는다.
- 시각 변경 전 [game-ui-composition](.agents/skills/game-ui-composition/SKILL.md)으로 범위를 분류한다. 일반 게임 로직 작업은 관련 실행 테스트만 수행한다.
- 2D 픽셀 스프라이트·타일·VFX 요청에는 [`$pixel-asset-foundry`](.agents/skills/pixel-asset-foundry/SKILL.md)를 우선 호출한다. Pixelbolt는 절차형 JSON 레시피 제작에 사용한다.
- 비픽셀 일러스트·배경·포트레이트·고해상도 UI 요청에는 `generate_gpt_image26.py --mode hq-direct`로 최고 품질 원화를 요청하고 응답 PNG를 후처리 없이 저장한다.
- 새 게임의 핵심 플레이를 정한 뒤, 생성된 `design/art-direction.md`와 `design/representative-scene.md`에 아트 기준과 대표 장면을 기록한다. 미술 방향의 사용자 확인이 필요한 경우 실제 실행 화면을 검토한 뒤 모션·효과 작업을 이어간다.
- 기존 컴포넌트, 사용자 변경 사항과 검증 흐름을 보존한다. 서로 충돌하는 규칙은 호환성, 렌더링 결과, 유지보수 비용으로 비교하고 채택 근거를 해당 프로젝트의 설계 문서에 적는다.
- 설치, 검증, 새 게임 생성과 공통 스킬 버전 관리는 [작업공간 안내](docs/workspace.md)를 따른다. 각 프로젝트의 잠금 파일, 버전 및 자동 검증을 소스와 함께 보관한다. 테스트 자산은 배포 빌드에서 제외한다.
- 새 Cloud 체크아웃에 필요한 도구가 준비되지 않은 경우 저장소 루트에서 `bash tools/setup-workspace.sh godot` 또는 `bash tools/setup-workspace.sh phaser4`를 먼저 실행한다. 두 엔진을 함께 준비하거나 검증하는 작업에는 `all`을 사용한다.
- 새 Steam용 2D 픽셀아트 프로젝트는 `bash tools/new-game.sh godot 이름 --pixel`로 만든다. 생성된 폴더에서 최초 한 번 `make setup`을 실행한 뒤 `make verify`로 검증한다. [픽셀 하네스 스킬](.agents/skills/godot-pixel-harness/SKILL.md)

## Godot

- 엔진 작업에는 [godot-game-development](.agents/skills/godot-game-development/SKILL.md)를 사용한다. 루트 스모크 씬의 실행과 검증은 [README](README.md)를 따른다.

## Phaser 4

- 작업공간과 검증 명령은 [Phaser 지침](phaser4/AGENTS.md)과 잠금 파일을 따른다. Phaser API는 해당 릴리스의 스킬과 설치된 타입을 확인한다.
