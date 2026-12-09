# Gamedev 하네스 작업 지침

- Codex Cloud 작업은 `/workspace/gamedev`에서 시작한다. 엔진 작업은 해당 프로젝트 폴더와 배포된 지침을 사용한다. [Afterlight Godot](templates/godot4-2d/AGENTS.md) · [Phaser 4 유물 수집](templates/phaser4-2d/AGENTS.md)
- 사용자가 모드를 지정하지 않으면 `Autonomous`로 조사, 설계, 구현, 검증까지 진행한다. `Supervised`는 기반 정비와 Major 구도 확정 시점에, `Manual`은 주요 설계 결정마다 사용자 확인을 받는다.
- 스킬은 `core/skills/`, 프로젝트 공통 지침과 엔진별 지침은 `core/AGENTS.template.md`에서 수정한다. 동기화 후 두 템플릿의 잠금 파일과 배포 결과를 함께 검증한다. [동기화 명령](docs/workspace.md#하네스-동기화)
- 기존 컴포넌트, 사용자 변경 사항과 검증 흐름을 보존한다. 시각 변경 전 범위를 분류하고, 일반 로직 작업은 관련 실행 테스트를 수행한다. [UI 작업 절차](core/skills/common/game-ui-composition/SKILL.md)
- 설치, 전체 검증과 새 게임 생성은 작업공간 안내를 따른다. [작업공간 안내](docs/workspace.md)
