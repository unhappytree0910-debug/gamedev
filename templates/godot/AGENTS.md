# Godot 게임 작업 지침

- 이 프로젝트 폴더에서 `project.godot`을 연다. 엔진 및 Web 설치·실행·검증은 [README](README.md)를 따른다.
- 게임 구현은 [godot-game-development](.agents/skills/godot-game-development/SKILL.md), 화면 변경은 [game-ui-composition](.agents/skills/game-ui-composition/SKILL.md)을 사용한다. 이 게임의 Figma 원본과 토큰 대응표는 프로젝트 문서에 기록한다.
- 새 게임의 핵심 플레이를 정한 뒤 [아트 방향서](design/art-direction.md)와 [대표 장면 검토](design/representative-scene.md)로 화면 방향을 정리한다.
- 픽셀 에셋은 [`$pixel-asset-foundry`](.agents/skills/pixel-asset-foundry/SKILL.md)를 우선 사용한다. 비픽셀 고해상도 원화는 같은 스킬의 `hq-direct`로 요청해 응답 PNG를 그대로 저장한다.
