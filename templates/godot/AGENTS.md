# Godot 게임 작업 지침

- `project.godot`을 진입점으로 사용한다. 엔진은 Gamedev 공용 설치 스크립트가 고정한 Godot 버전을 사용한다.
- 화면 변경에는 [game-ui-composition](.agents/skills/game-ui-composition/SKILL.md)을 적용한다. 새 디자인을 시작할 때 이 게임의 Figma 원본을 연결하고 토큰 매핑과 캡처를 이 프로젝트에 보관한다.
- 기존 씬과 컴포넌트를 재사용한다. 입력, 상태 변경, 포커스, 읽기와 화면 폭은 실제 화면에서 검증한다.
