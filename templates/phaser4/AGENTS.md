# Phaser 4 게임 작업 지침

- 이 프로젝트 폴더에서 작업한다. Node와 npm 의존성은 `.nvmrc`와 `package-lock.json`을 사용하고, 설치 및 검증 명령은 [README](README.md)를 따른다.
- 실행 진입점은 `src/main.ts`다. 버전과 제거된 API는 [호환성](.agents/skills/phaser4-guardrails/SKILL.md), 부팅과 종료는 [씬과 수명](.agents/skills/phaser4-lifecycle-scenes/SKILL.md)을 확인한다. 기능별 가드레일은 [렌더링](.agents/skills/phaser4-rendering-vfx/SKILL.md), [물리](.agents/skills/phaser4-physics/SKILL.md), [월드와 입력](.agents/skills/phaser4-world-viewport-input/SKILL.md)에서 찾는다. API 서명과 예제는 설치 타입과 [API 목차](docs/api-ref/INDEX.md)를 대조한다.
- 화면 설계에는 [game-ui-composition](.agents/skills/game-ui-composition/SKILL.md)을 사용한다. 조작, 목표, 결과, 재시작을 실행할 수 있는 한 판을 만들고 배포 빌드에서 해당 입력을 확인한다.
- 새 게임의 핵심 플레이를 정한 뒤 [아트 방향서](design/art-direction.md)와 [대표 장면 검토](design/representative-scene.md)로 화면 방향을 정리한다.
- 픽셀 에셋은 [`$pixel-asset-foundry`](.agents/skills/pixel-asset-foundry/SKILL.md)를 우선 사용한다. 비픽셀 고해상도 원화는 같은 스킬의 `hq-direct`로 요청해 응답 PNG를 그대로 저장한다.
- 에셋 반입·검수·출시는 [gamedev-assets](.agents/skills/gamedev-assets/SKILL.md), [gamedev-playtest](.agents/skills/gamedev-playtest/SKILL.md), [gamedev-release](.agents/skills/gamedev-release/SKILL.md)를 따른다.
