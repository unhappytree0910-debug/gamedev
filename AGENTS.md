# Gamedev 공통 작업 지침

- 새 Codex Cloud 작업은 `/workspace/gamedev`에서 시작한다. Afterlight와 공통 도구는 저장소 루트에서, Phaser 4 유물 수집 프로젝트는 `/workspace/gamedev/phaser4`에서 작업한다. 대상 프로젝트의 `AGENTS.md`, 관련 코드·테스트와 작업에 해당하는 스킬부터 읽는다. 검색은 해당 프로젝트와 파일 유형으로 좁혀 시작하고, 공통 구현이나 다른 엔진까지 영향이 이어질 때 범위를 넓힌다.
- 사용자 지정이 없으면 `Autonomous`로 조사, 설계, 구현, 검증까지 진행한다. `Supervised`는 기반 정비와 Major 구도 확정 시점, `Manual`은 주요 설계 결정마다 사용자 확인을 받는다.
- 시각 변경 전 [game-ui-composition](.agents/skills/game-ui-composition/SKILL.md)으로 범위와 ImageGen 레이아웃 탐색 적용 여부를 정한다. 이미지 에셋 제작은 스킬의 [ImageGen 에셋 제작](.agents/skills/game-ui-composition/SKILL.md#imagegen-에셋-제작) 절차에서 시작한다. 일반 게임 로직 작업은 관련 실행 테스트만 수행한다.
- 픽셀아트 게임은 [공통 픽셀 격자와 검증 규칙](.agents/skills/game-ui-composition/SKILL.md#픽셀아트)을 적용한다. 새 Godot·Phaser 4 픽셀아트 게임에는 [생성 명령의 `--pixel-art` 옵션](docs/workspace.md#새-게임과-예제)을 사용한다.
- 기존 컴포넌트, 사용자 변경 사항과 검증 흐름을 보존한다. 서로 충돌하는 규칙은 호환성, 렌더링 결과, 유지보수 비용으로 비교하고 채택 근거를 [체크포인트](design/checkpoints.md)에 적는다.
- 설치, 검증, 새 게임 생성과 공통 스킬 버전 관리는 [작업공간 안내](docs/workspace.md)를 따른다. 각 프로젝트의 잠금 파일, 버전 및 자동 검증을 소스와 함께 보관한다. 테스트 자산은 배포 빌드에서 제외한다.
- 새 Cloud 체크아웃에 필요한 도구가 준비되지 않은 경우 저장소 루트에서 `bash tools/setup-workspace.sh godot` 또는 `bash tools/setup-workspace.sh phaser4`를 먼저 실행한다. 두 엔진을 함께 준비하거나 검증하는 작업에는 `all`을 사용한다.

## Afterlight Godot 검증 프로젝트

- 엔진 작업에는 [godot-game-development](.agents/skills/godot-game-development/SKILL.md)를 사용한다. [Figma Design](https://www.figma.com/design/yj5yq098rjbwOH1h0WjGzr), [Godot 실행](README.md), [에셋 매니페스트와 제작 절차](assets/README.md), [탐사 디렉터리 설계 사례](.agents/skills/game-ui-composition/references/expedition-directory.md)를 참고한다.

## Phaser 4 유물 수집 프로젝트

- 프로젝트에는 [Phaser 지침](phaser4/AGENTS.md)과 잠금 파일, 엔진 버전에 맞는 공식 스킬이 있다.
