# 유물 수집 UI 체크포인트

## 1. 환경과 규칙 통합

| 항목 | 확인 및 판단 |
|---|---|
| 채팅 작업본 | `/workspace/gamedev`, `work`, 작업 전 HEAD `b352978`. 초기 Git 작업 트리는 깨끗했다. GitHub 원격은 `unhappytree0910-debug/gamedev`다. |
| 실행 화면 | `index.html` → `src/main.ts` → `new Phaser.Game` → `MainScene`. Phaser `4.2.1`, 기본 `Phaser.AUTO`, `?renderer=canvas`는 Phaser의 Canvas 렌더러다. Playwright가 실제 WebGL과 Canvas 컨텍스트를 확인한다. |
| 별도 작업본 | `/workspace/Phaser4-Starter`는 Git 체크아웃이 없는 POBIT ARENA이다. `src/main.ts`와 `ArenaRenderer.ts`가 `requestAnimationFrame`과 `getContext("2d")`를 사용한다. `npm run test:e2e -- --config work/cloud/playwright.config.mts`가 이 작업본의 테스트 경로다. |
| 기존 런타임 | `gamedev`의 `package-lock.json`으로 Vite 8.4.1, TypeScript 7.0.2, Playwright 1.65.2, Biome 2.6.9, Phaser 4.2.1을 고정한다. Cloud는 Node 24.22.3 / npm 11.19.1이고 `.nvmrc`는 24.22.1이다. |
| 디자인과 에셋 | 기존 `src/style.css`에 일부 CSS 변수가 있었고 별도 Figma 매핑이나 Code Connect 파일은 없었다. Tiny Dungeon/기존 오디오와 Noto Sans KR Variable을 재사용했다. 생성 원본의 1400px 웹용 파생본 `src/ui/ruins.webp`를 무대 외곽에 추가했다. [에셋 기록](../assets.md) |
| 첨부 문서 | ZIP의 Composition Skill, 탐사 디렉터리 사례, 체크포인트, Figma 대응표, 최종 보고서, 진단 스크립트를 참조했다. ZIP과 첨부 폴더에서 이 파이프라인의 별도 원본 마스터 프롬프트를 찾지 못했다. 별도 POBIT 명세 01–03은 이전 게임 사례다. 현재 사용자가 요청한 Phaser 작업 순서와 승인 범위를 따랐다. |
| 지침 결정 | `ADD` 프로젝트 Composition Skill과 토큰 대응표. `EXTEND` 기존 AGENTS와 `gamedev-playtest`의 연결. 공식 Phaser 스킬과 기존 빌드·테스트는 재사용한다. Godot Control/Theme 규칙은 이 플레이 화면의 DOM/Phaser 역할에 대응시켰다. |
| 스킬 탐색 | Codex 로컬 app-server의 `skills/list`를 `cwd=/workspace/gamedev`, `forceReload=true`로 호출했다. `game-ui-composition`과 `gamedev-playtest`가 각각 `scope: repo`, `enabled: true`로 반환됐다. |

## 2. 기준 화면과 과업

Major다. 실제 게임의 첫 화면, 플레이 중 HUD, 일시정지와 복귀를 한 과업으로 묶었다. 좌표, 벽 충돌, 세 유물의 위치, 이동 규칙을 유지한다. 닫힘과 재시작을 구별하고 유지하는 상태를 명시한다.

| 흐름 | 행동 횟수 | 복귀 상태 |
|---|---:|---|
| 입장 → 시작 | 1 | 초기 좌표, 0/3 |
| 플레이 → 일시정지 → 계속하기/닫기 | 2 | 캐릭터 위치·수집 수와 열었던 컨트롤의 포커스 |
| 플레이 → Escape → Escape | 2 | 캐릭터 위치·수집 수와 직전 포커스 |
| 일시정지에서 사운드 선택 → 닫기 | 2 | 같은 위치·수집 수, 사운드 설정은 재접속 이후에도 보존 |
| 3/3 → 다시 시작 | 1 | 플레이 상태로 진입하며 위치·수집 수 초기화, 사운드 설정 보존 |

| 우선순위 | 정보와 배치 |
|---|---|
| P0 | 실시간 보드와 시작/계속하기. 실행 가능한 행동 하나에 호박색을 사용한다. |
| P1 | 유물 진행 수치, 현재 상태, 일시정지, 방향 버튼. 진행은 색과 숫자로 함께 표시한다. |
| P2 | 사운드 설정, 입력 힌트. 시야를 확보하도록 비중을 줄인다. |
| P3 | 무대 배경 아트. 게임 오브젝트와 버튼을 식별하는 데 필요한 대비를 먼저 확보한다. |

실제 에셋 로딩 중에는 HTML progress, 로딩 실패에는 새로고침 안내를 노출한다. 진행 수치는 0/3부터 3/3까지, 시각 검수의 긴 문구는 합성 한국어·영어 한 문단으로 시험한다. 게임은 한국어 화면이다. [기존 데스크톱](evidence/before-desktop.png) · [기존 모바일](evidence/before-mobile.png) · [기존 일시정지](evidence/before-pause-mobile.png)

## 3. 상용 레퍼런스와 시안

- **Into the Breach**의 공개 전투 화면은 보드와 턴 행동을 큰 면적으로 두고, 별도 위치에서 목표와 수치를 훑게 한다. 보드와 행동 패널의 분리, 보조 설명의 낮은 비중을 적용했다. 상용 게임의 지형·아이콘·구체적 레이아웃은 사용하지 않았다. [Subset Games 발표 자료](https://media.gdcvault.com/gdc2019/presentations/Into%20the%20Breach%20Postmortem%20Final.pdf#page=2)
- **Shovel Knight Pocket Dungeon** 공식 매뉴얼은 게임판과 HUD를 별도로 설명한다. 반복되는 픽셀 타일 속에서도 목표를 읽을 수 있도록 보드 색을 청회색 계열, 주요 행동은 호박색 계열로 잡았다. 장비나 정보를 동시에 늘리는 것은 유물 세 개 과업에 부적합했다. [Yacht Club Games HUD 매뉴얼](https://www.yachtclubgames.com/blog/shovel-knight-pocket-dungeon-instruction-manual/)

평가는 관찰 가능한 데스크톱 항목의 설계 판단이다. 위계 20, 구도 20, 동선 15, 초점 15, 밀도 10, 정렬 10, 가독성 5로 합계 95점이다. 모바일 적합성은 후보 점수와 별도로 실제 실행을 확인했다.

| 후보 | 위계 | 구도 | 동선 | 초점 | 밀도 | 정렬 | 가독성 | 합계와 평가 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| A · 좌측 보드 / 오른쪽 목표와 조작 | 18 | 18 | 14 | 13 | 8 | 9 | 5 | 85/95. 높은 보드 비중과 묶인 목표·CTA로 시선 이동이 짧다. |
| B · 와이드 보드 / 하단 가로 명령 영역 | 16 | 16 | 12 | 11 | 7 | 8 | 4 | 74/95. 가로 아트는 넓으나 플레이 버튼이 화면 하단으로 밀리고 항목을 옆으로 훑는다. |
| C · 좌측 목표 / 우측 보드 | 16 | 15 | 12 | 12 | 7 | 7 | 4 | 73/95. CTA 발견은 빠르나 실제 게임 위치에 대한 시선 전환이 크고, 모바일에서 순서를 다시 정해야 한다. |

Autonomous로 A를 선택했다. 세 시안에는 동일한 제목, 보드, 문구, 0/3, 시작과 방향 버튼을 유지했다. [A](evidence/wireframe-a.png) · [B](evidence/wireframe-b.png) · [C](evidence/wireframe-c.png) · [Mid-Fi](evidence/mid-fi.webp)

Mid-Fi에서 실제 Tiny Dungeon 판은 읽기 쉬웠고, 사원 아트의 밝은 우상단과 보드의 흰 벽이 버튼과 경쟁했다. 외곽만 어둡게 다듬고 보드 중앙의 대비는 유지했다. 초기 브라우저 캡처에서 320px 일시정지 화면 아래에 스크롤 가능 영역이 노출됐고 데스크톱 패널의 하단선도 무대와 어긋났다. 열린 모달의 배경 스크롤을 잠그고 두 열의 높이를 맞춘 뒤 다시 렌더링했다. [수정 전 320](evidence/iteration-1-compact.png) · [수정 후 320](evidence/after-pause-compact.png)
