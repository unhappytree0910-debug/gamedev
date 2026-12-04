# Phaser 4 프로젝트 지침

- 사용자에게 한국어로 설명한다. 엔진과 개발 도구의 버전은 package.json과 package-lock.json을 기준으로 삼는다.
- 설치 버전의 Phaser 타입과 공식 문서, 같은 릴리스의 .agents/skills를 우선한다. 공식 스킬은 Phaser v4.2.1의 41be1e462bc600064e498cba370bfa8c5c055a22에서 가져왔다.
- 엔진 진입점은 src/main.ts이며 샘플 장면은 src/MainScene.ts다. 새 게임에서 재사용할 때는 게임 규칙과 렌더링을 분리한다.
- 기능 참고용 Phaser 공식 예제는 .tooling/references/phaser-examples/public/src에 있다. 예제의 API를 설치된 Phaser 버전의 타입과 대조한다.
- 에셋을 반입하거나 변환할 때 docs/assets.md에 따라 편집 원본, 런타임 출력, 크레딧을 함께 관리한다.
- 작업 후 npm run lint와 npm test를 실행한다. 입력·렌더러·오디오·반응형 화면을 변경하면 npm run test:browsers와 docs/quality.md의 대상 검수를 적용한다.
- Cloud 도구 설치와 선택형 플랫폼 도구는 docs/toolchain.md를 따른다.

## 게임 UI 작업

- 시각 변경 전 `$game-ui-composition`으로 작업 범위를 분류한다. [유물 수집 사례](docs/ui-pipeline/relic-hunt.md)와 Phaser 개발용 `gamedev-playtest`를 사용한다.
- 편집 가능한 Figma와 [엔진 대응표](docs/ui-pipeline/figma-map.md)를 사용한다. 디자인 시스템을 먼저 검색한다. Figma 값과 `src/ui/tokens.css`를 대조하고, 모션 요구와 권한을 확인한다.
- Phaser가 보드와 게임 규칙을 제공한다. DOM과 시맨틱 컨트롤은 HUD·모달을 담당하며 입력·포커스는 동일한 Phaser 상태에 연결한다. 기존 렌더러와 런타임 의존성을 우선 재사용한다.
- 키보드·터치·닫기·복귀·선택 유지·반복 입력·모션 감소를 실제 브라우저에서 확인한다. Major는 전후, Figma와 엔진, 상용 사례 비교와 그레이스케일·블러·축소 렌더를 남긴다.
