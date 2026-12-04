---
name: game-ui-composition
description: Plan and validate game UI composition in this project. Use for player flows, new screens, changes to action priority or layout, visual reviews, and UI state changes that need a render. Skip for nonvisual game logic.
---

# Game UI composition

1. 분류한다. `Minor`는 기존 문구, 아이콘, 간격의 국소 변경이다. `Standard`는 승인된 패턴으로 상태, 팝업, 정보를 추가하는 작업이다. `Major`는 핵심 화면, 새로운 내비게이션, P0 행동, 화면 구조를 바꾸는 작업이다.
2. `Standard` 이상은 진입, 선택, 확인, 취소, 복귀를 한 흐름으로 검토한다. 기본 과업과 조작 횟수, 보존할 선택이나 스크롤, 화면비와 입력을 정한다. 정보와 행동을 P0~P3로 표시하고 빈 상태, 오류, 최장 문자열과 최대 데이터도 정의한다. `Minor`는 기존 패턴과 영향받는 상태를 확인한다.
3. `Major`는 출처가 있는 유사 화면을 2~3개 관찰하고, 같은 데이터로 적어도 세 가지 공간 분할을 그린다. 콘텐츠의 그룹·정렬, 경쟁 초점, 터치 영역과 행동 위치를 비교한다. 기존에 검증되고 승인된 동일 패턴을 재사용하면 탐색 축소의 근거를 남긴다.
4. 최상위 후보에 대표 아트, 타이포그래피, 색과 버튼 무게를 적용한다. 정보 위계와 CTA, 작은 화면에서의 과업 비용을 다시 확인한다. 실행 모드에 맞춰 선택하거나 승인을 받은 후 하이파이 Figma 프레임과 변수·컴포넌트에 반영한다.
5. 프로젝트가 현재 쓰는 엔진과 UI 렌더러를 확인한다. Godot에서는 `Control`, `Container`, `Theme`, `Tween`을 활용한다. Phaser에서는 프로젝트의 Game Objects, 입력, Tween과 기존 UI 컴포넌트를 활용한다. 모달 입력과 닫힘 후 포커스를 확인하고, 애니메이션 중 입력과 모션 감소를 시험한다. 선택, 잠김, 오류는 텍스트 또는 형태로도 구별한다.
6. 실제 렌더링을 열고 스켈레톤·흑백·블러·축소로 시각적 무게를 점검한다. 긴 한국어 및 영어, 지원 폭, 안전 여백, 키보드와 터치를 시험한다. Major는 Figma 충실도, 상용 레퍼런스, 변경 전후를 각각 비교하고 가능한 경우 구현자와 별도인 리뷰를 받는다.
7. 관련 상태를 다시 렌더링한 후 발견 사항, 승인 여부, 캡처와 재사용 조건을 가까운 지식 문서에 남긴다. 실제 사용자 반응이 없는 추론은 가설로 표시한다.

프로젝트의 `AGENTS.md`에서 사용할 Figma 원본, 기존 사례와 검증 명령을 확인한다.
