# Phaser 4 프로젝트 지침

- 사용자에게 한국어로 설명한다. 엔진과 개발 도구의 버전은 package.json과 package-lock.json을 기준으로 삼는다.
- `phaser4`에서 변경할 코드와 테스트를 먼저 찾고, 관련 API의 타입과 같은 릴리스의 `.agents/skills` 항목을 읽는다. 공식 스킬은 Phaser v4.2.1의 `41be1e462bc600064e498cba370bfa8c5c055a22`에서 가져왔다. 부팅은 `game-setup-and-config`, 모바일 화면 크기·회전은 `scale-and-responsive`, 스프라이트는 `sprites-and-images`, 여러 오브젝트에 공통인 속성은 `game-object-components`에서 시작한다. 추가 API 확인이 필요하면 설치 버전에 맞는 공식 문서를 읽는다.
- 엔진 진입점은 src/main.ts이며 샘플 장면은 src/MainScene.ts다. 새 게임에서 재사용할 때는 게임 규칙과 렌더링을 분리한다.
- 기능 참고용 Phaser 공식 예제는 .tooling/references/phaser-examples/public/src에 있다. 예제의 API를 설치된 Phaser 버전의 타입과 대조한다.
- 이미지 에셋 제작은 `$game-ui-composition`의 ImageGen 에셋 제작 절차를 따른다. 에셋을 반입하거나 변환할 때는 [에셋 제작 안내](docs/assets.md)에 따라 편집 원본, 런타임 출력, 크레딧을 함께 관리한다.
- 실행 검증과 범위 선택은 [gamedev-playtest](.agents/skills/gamedev-playtest/SKILL.md)를 따른다.
- Cloud 도구 설치와 선택형 플랫폼 도구는 docs/toolchain.md를 따른다.

## 게임 UI 작업

- 시각 변경은 `$game-ui-composition`으로 범위를 정한다. 기존 패턴이나 디자인 원본을 대조할 때 [유물 수집 사례](docs/ui-pipeline/relic-hunt.md)와 [Figma 엔진 대응표](docs/ui-pipeline/figma-map.md)의 관련 부분을 확인한다. 실행 토큰은 `src/ui/tokens.css`에 있다.
- Phaser가 보드와 게임 규칙을 제공한다. DOM과 시맨틱 컨트롤은 HUD·모달을 담당하며 입력·포커스는 동일한 Phaser 상태에 연결한다. 기존 렌더러와 런타임 의존성을 우선 재사용한다.
