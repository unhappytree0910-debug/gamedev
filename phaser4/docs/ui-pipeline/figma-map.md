# 유물 수집 Figma·Phaser 4 대응표

이 문서는 상시 패널을 쓰던 시안의 Figma와 구현 대응 기록이다. 현재 실행 화면에는 상단 HUD, 하단 방향 버튼, 보드 위 시작·완료 카드가 적용된다. [현재 구현과 캡처](relic-hunt.md#현재-플레이-화면)

## 파일과 권한

현재 Figma 연결은 Starter 플랜의 View 좌석이다. 개인 Draft에서는 새 파일과 편집 가능한 프레임·컴포넌트·변수를 직접 생성하고, 다시 읽은 뒤 Figma 렌더러에서 캡처했다. Afterlight의 `Composition` 페이지와 대응표는 읽을 수 있었다. `gamedev`에 연결된 기존 Figma 파일이나 Code Connect 매핑은 발견되지 않아 이 게임용 로컬 컴포넌트와 변수 컬렉션을 만들었다. 기존 Afterlight 파일은 참조에 사용했다. [Gamedev Relic Hunt UI](https://www.figma.com/design/Xj88ncTPnYBPUDxbSPR75q) · [Afterlight Composition](https://www.figma.com/design/yj5yq098rjbwOH1h0WjGzr?node-id=0-1)

| 상태 | Figma 프레임 | 실제 브라우저 |
|---|---|---|
| 데스크톱 준비 1440×900 | [Desktop](https://www.figma.com/design/Xj88ncTPnYBPUDxbSPR75q?node-id=3-25) · [Figma 렌더](evidence/figma-desktop.png) | [실제 준비](evidence/after-desktop.png) |
| 모바일 준비 390×844 | [Mobile](https://www.figma.com/design/Xj88ncTPnYBPUDxbSPR75q?node-id=3-57) · [Figma 렌더](evidence/figma-mobile.png) | [실제 준비](evidence/after-mobile.png) |
| 모바일 일시정지 390×844 | [Pause](https://www.figma.com/design/Xj88ncTPnYBPUDxbSPR75q?node-id=3-89) · [Figma 렌더](evidence/figma-pause.png) | [실제 일시정지](evidence/after-pause-mobile.png) |

## 프레임과 구현

| Figma | 구현 | 대응과 책임 |
|---|---|---|
| `Header`, `Relic emblem`, `Control / 사운드 켜짐` | `index.html`의 `.page-header`, `src/main.ts`의 `toggleSound` | 제목·음소거 토글은 HTML. `aria-pressed` 값과 화면 문구를 통일하고 브라우저 저장소에 보존한다. |
| `Playfield`의 배경·보드 | `.stage`, `#game`, `src/MainScene.ts` | 사원 외곽은 CSS 배경 WebP, 보드·픽셀 오브젝트·보상은 Phaser. `Phaser.AUTO`가 WebGL을 선택하거나 Canvas 렌더러를 사용한다. |
| `Objective and controls`, `Relic 1–3` | `.mission`, `#challenge-title`, `#status`, `.progress-group`, `#relic-meter` | 씬 이벤트가 제목, 설명, 수집 수치를 갱신한다. 기본 정보는 DOM 텍스트, 세 칸은 같은 값을 보여 주는 시각 보조 자료다. |
| `Action / 시작`, 방향 키 인스턴스 | `#start`, `#pause`, `[data-direction]` | 주요 버튼과 이동은 HTML 버튼을 사용한다. 브라우저의 키보드 이벤트와 터치 버튼이 같은 Phaser 씬 명령을 호출한다. |
| `Paused scrim`, `Pause dialog` | `dialog`, `::backdrop`, `#pause-sound`, `#resume`, `#close-pause` | HTML 모달의 포커스 범위·취소 동작을 사용한다. 진입 포커스를 저장하고 복귀 시 복원한다. Phaser 씬의 플레이 상태가 일시정지·복귀를 결정한다. |

## 토큰과 모션

`Relic Hunt / UI` 컬렉션을 [tokens.css](../../src/ui/tokens.css)와 대조한다. Figma의 길이·시간은 Number 변수이고 구현에서 `px`·`ms`를 붙인다. 실행 중에는 Git의 CSS 변수가 기준이다. 타이포그래피는 Figma의 Noto Sans KR과 브라우저의 Noto Sans KR Variable을 사용한다. 가변 굵기와 한글 줄바꿈은 실제 화면 캡처에서 판정한다.

| Figma 변수 | CSS 속성 | 값 |
|---|---|---|
| `surface/page` · `surface/panel` · `surface/control` · `surface/border` | `--ui-page` · `--ui-panel` · `--ui-control` · `--ui-border` | `#151812` · `#23271c` · `#302f24` · `#615943` |
| `text/main` · `text/muted` | `--ui-ink` · `--ui-muted` | `#f9edd4` · `#d1c5a9` |
| `action/primary` · `action/ink` | `--ui-accent` · `--ui-accent-ink` | `#edb664` · `#21180d` |
| `focus/outline` · `relic/filled` · `relic/track` | `--ui-focus` · `--ui-filled` · `--ui-track` | `#9ae2d9` · `#78cfc5` · `#716950` |
| `radius/panel` · `radius/control` | `--ui-radius-panel` · `--ui-radius-control` | 14px · 8px |
| `size/touch` · `space/stage-gap` | `--ui-touch` · `--ui-layout-gap` | 44px · 24px |
| `motion/dialog-ms` · `motion/dialog-offset` | `--ui-dialog-enter` · `--ui-dialog-offset` | 180ms · 8px |
| `motion/spark-ms` | `--ui-spark` | 275ms |

모달은 브라우저 Web Animations API에서 투명도와 세로 위치를 `cubic-bezier(.2,.72,.25,1)`로 전환한다. 닫힘은 즉시 처리한다. 보상 효과는 Phaser Tween의 기본 이징으로 투명도와 크기를 전환한다. `prefers-reduced-motion: reduce`에서는 진입 전환과 보상 효과를 생략하고, 설정을 바꾸면 진행 중인 장식 모션을 정리한다. Figma Motion API에서 기본 애니메이션 스타일 7개를 읽었고 Pause 프레임에 저장된 타임라인은 없었다. 현재 동작은 위 토큰과 네이티브 런타임으로 구현했다.

## 비교와 이미지 연결 상태

주요 프레임 경계, 모바일의 보드→목표→조작 순서, 모달 중심, 버튼 너비를 실제 브라우저와 맞췄다. Figma 라이브 페이지 캡처 스크립트와 이미지 업로드 주소는 Cloud 프록시에서 HTTP 403을 반환했다. Figma에는 편집 가능한 배치와 두 아트를 근사한 벡터가 들어 있다. Phaser 타일과 사원 WebP의 원본 픽셀, 테두리 음영, 글꼴 줄 높이와 캔버스 내용은 브라우저 렌더가 기준이다. 비교 이미지에서 각 쌍의 왼쪽은 Figma, 오른쪽은 브라우저다. [Figma와 브라우저 비교](evidence/figma-runtime.webp)
