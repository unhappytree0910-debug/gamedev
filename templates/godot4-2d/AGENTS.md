# 게임 프로젝트 작업 지침

- 프로젝트 폴더에서 작업하고 실행·설치·검증 명령은 [README](README.md)를 따른다. 사용자에게 한국어로 설명한다.
- 사용자가 모드를 지정하지 않으면 `Autonomous`로 조사, 설계, 구현, 검증까지 진행한다. `Supervised`는 기반 정비와 Major 구도 확정 시점에, `Manual`은 주요 설계 결정마다 사용자 확인을 받는다.
- 시각 변경 전 [game-ui-composition](.agents/skills/game-ui-composition/SKILL.md)으로 범위를 분류한다. 일반 게임 로직 변경은 관련 실행 테스트를 수행한다.
- 기존 컴포넌트, 사용자 변경 사항과 검증 흐름을 보존한다. 규칙이 충돌하면 호환성, 렌더링 결과, 유지보수 비용을 비교해 프로젝트 문서에 결정 근거를 기록한다.
- 버전과 잠금 파일, 자동 검증을 소스와 함께 관리한다. 테스트 자산은 배포 빌드에서 제외한다.
- 에셋의 편집 원본, 런타임 출력, 출처와 크레딧을 함께 관리한다. 입력·화면 크기·배포 빌드의 검증 범위는 [gamedev-playtest](.agents/skills/gamedev-playtest/SKILL.md)를 참고한다.

## Godot 4

- `project.godot`을 열고 [godot-game-development](.agents/skills/godot-game-development/SKILL.md)에서 씬, GDScript, 입력, 저장, 내보내기 지침을 확인한다.
- `res://` 경로는 `project.godot` 기준으로 유지한다. 화면 변경 시 프로젝트의 Figma 원본과 실행 토큰 대응표를 확인한다.
- Afterlight에서는 [에셋 매니페스트](assets/README.md), [설계 체크포인트](design/checkpoints.md), [탐사 디렉터리 사례](.agents/skills/game-ui-composition/references/expedition-directory.md)를 사용한다. [Figma 원본](https://www.figma.com/design/yj5yq098rjbwOH1h0WjGzr)
