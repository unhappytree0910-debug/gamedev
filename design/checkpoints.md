# Afterlight UI 파이프라인 체크포인트

## Checkpoint 1

- 2026-12-04 조사에서 Codex Cloud Debian 13과 Godot `4.7.2.stable.official.ed1daf0bf`를 확인했다. 연결된 `gamedev`는 원격 브랜치와 커밋이 없는 저장소였다. 사용자가 빈 저장소를 기준으로 한 Godot 검증용 UI를 선택했다. 실행 모드는 `Autonomous`다.
- Git 체크아웃에 기존 `AGENTS.md`, 엔진 소스, 잠금 파일, 테스트, 디자인 에셋과 기준 캡처가 없었다. 새 지침과 Composition Skill을 추가했다. 통합 결정은 `ADD`이며 이전 규칙과 충돌하는 항목은 확인되지 않았다.
- Figma MCP의 `whoami`는 Starter의 View seat를 반환했다. 연결된 계정의 전용 [Figma 초안](https://www.figma.com/design/yj5yq098rjbwOH1h0WjGzr) 생성과 빈 페이지 읽기를 확인했다. 구독된 범용 라이브러리에서 탐사 레이아웃과 매칭되는 화면을 찾지 못했다. Material 3 진행률 컴포넌트의 로딩 의미와 스타일 대신 현재 화면의 장비 준비도 표시를 로컬 컴포넌트로 설계한다.
- Godot 네이티브 UI, Python 표준 라이브러리, ImageMagick과 설치된 Chromium을 검증 경로로 정했다. 프로젝트 의존성을 추가할 필요가 없는 Iconify, Sharp, SVGO, resvg, FFmpeg, Rive는 설치하지 않는다.
- 대표 화면은 탐사 디렉터리로 선택했다. 경로 선택, 브리핑, 등록, 비행 기록 간 컨텍스트와 공통 버튼·패널·진행률을 한 과업에서 검증할 수 있다. [과업, 위계, 레퍼런스와 평가표](../.agents/skills/game-ui-composition/references/expedition-directory.md)

## Checkpoint 2

- 동일한 고정 데이터로 Figma에서 세 가지 편집 가능한 1440 × 900 와이어프레임을 렌더링했다. 분리된 리뷰에서 검증 가능한 95점 중 A 81점, B 66점, C 62점이었다. 반응형·안전 영역 5점과 실제 입력·접근성은 이 비교에서 미검증이다.
- A는 목록의 세 경로를 같은 열에서 비교하고 선택된 제목, 목표와 CTA를 한 영역에서 찾을 수 있다. B는 아트의 너비가 넓고 좁은 화면에서 선택과 CTA의 거리가 늘어난다. C는 카드가 개별 지역을 보여 주는 대신 큰 썸네일들이 선택된 경로의 설명과 경쟁한다.
- A에 실제 사용할 풍경, 썸네일, 색상, 표시 글꼴과 큰 CTA를 적용했다. 지역을 고르는 화면이라 중계소가 있는 환경 아트로 시각적 무게를 시험했다. 별도 미드파이 리뷰는 85/95였고, 제목과 하단 CTA가 같은 의사결정 영역으로 읽혔다. 수평선의 밝은 호박색이 CTA와 경쟁했고, 행 선택 상태와 위험도·시간이 더 뚜렷해야 했다.
- `Autonomous` 모드에서 A를 선택했다. 상단 광원을 한 단계 낮추고, 선택 행에 호박색 선과 방향 표식을 추가하고, 포커스는 민트색 테두리로 구분한다. 위험도 및 시간의 토큰을 13px로 올리고 좁은 화면에서는 CTA를 사실 정보 아래에 둔다. 선택은 이 검증용 구현의 설계 결정이며 사용자 승인은 프로젝트 범위에 한정된다.
- [A](../evidence/figma/wireframe-a.png) · [B](../evidence/figma/wireframe-b.png) · [C](../evidence/figma/wireframe-c.png) · [Mid-Fi](../evidence/figma/mid-fidelity.png) · [편집 가능한 Figma 탐색 영역](https://www.figma.com/design/yj5yq098rjbwOH1h0WjGzr?node-id=0-1)

## 재개 지점

- Codex `skills/list`에서 `game-ui-composition`을 `repo` 범위의 활성 스킬로 확인했다. 설계 변경 시 [Figma 대응표](figma-map.md)를 기준으로 해당 프레임, 토큰과 Godot 컴포넌트를 함께 확인한다.
- 시각 변경 후 브라우저 검증을 실행한다. 320px에서는 헤더와 좌우 여백, 스크롤로 CTA 접근, 두 모달 버튼의 수평 배치를 확인한다. [실행 방법](../README.md) · [최종 검증](final-report.md)
