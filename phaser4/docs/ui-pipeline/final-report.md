# 유물 수집 UI 파이프라인 적용 결과

`/workspace/gamedev`의 `work` 브랜치에서 기존 유물 수집 게임의 준비·플레이 HUD와 일시정지·복귀를 Major로 개선했다. 동일한 보드와 규칙 위에 플레이어의 과업을 연결했다. 데스크톱은 왼쪽에 보드, 오른쪽에 목표·진행·조작을 배치하고, 세로 모바일은 보드 아래에 같은 순서로 표시한다. 게임 코드는 Cloud 작업공간에 저장했다. [작업 체크포인트](checkpoints.md)

## 완료 기준

| 항목 | 상태 | 실행 결과와 근거 |
|---|---|---|
| 저장소, 진입점, 렌더러 식별 | **PASS** | `gamedev`의 Phaser `4.2.1`이 판을 렌더하고 DOM이 HUD를 제공한다. Playwright가 Chromium의 WebGL·Phaser Canvas를 각각 확인했다. 별도 `/workspace/Phaser4-Starter`의 POBIT ARENA는 Canvas 2D를 직접 호출한다. [환경 조사](checkpoints.md#1-환경과-규칙-통합) |
| 첨부 절차, 지침, 프로젝트 스킬 | **PASS** | Afterlight의 Composition 단계, 체크포인트, Figma·엔진 표, 진단을 이식했다. 새 프로젝트 Composition Skill과 기존 `gamedev-playtest`를 연결했다. Codex `skills/list`가 둘을 `scope: repo`, `enabled: true`로 발견했다. [AGENTS](../../AGENTS.md) · [유물 수집 설계 사례](relic-hunt.md) |
| 별도 원본 마스터 프롬프트 | **N/A** | ZIP과 첨부 폴더에 이 파이프라인의 별도 원본 프롬프트가 없었다. 요청 본문의 실행 순서와 완료 기준을 적용했다. [환경 조사](checkpoints.md#1-환경과-규칙-통합) |
| 레퍼런스, 기준 캡처, 세 구도, Mid-Fi | **PASS** | 상용 두 게임의 보드와 HUD 위계를 분석했다. 동일 콘텐츠를 세 구도로 렌더링했고 A가 85/95로 가장 높았다. 실제 픽셀 아트, 사원 배경, 한국어 타이포그래피와 CTA를 Mid-Fi에 반영했다. [시안과 비평](checkpoints.md#3-상용-레퍼런스와-시안) |
| Figma 권한과 하이파이 연결 | **PARTIAL** | 기존 Afterlight 참조 읽기, 개인 Draft 편집, 세 하이파이 프레임, 재사용 컴포넌트, 로컬 변수, 실제 화면 치수와 Figma 렌더를 확인했다. Draft의 배경과 보드는 원본을 근사한 편집 가능 벡터다. [Figma 대응표](figma-map.md) · [나란히 비교](evidence/figma-runtime.webp) |
| 원본 이미지 전송과 자동 라이브 캡처 | **BLOCKED** | Figma 캡처 스크립트와 승인된 이미지 업로드 연결이 Cloud 프록시에서 HTTP 403을 반환했다. 캡처 상태는 완료가 확인되지 않았다. 게임에서는 그대로 원본 런타임 에셋을 렌더했다. [Figma 연결 상태](figma-map.md#비교와-이미지-연결-상태) |
| 키보드, 터치, 일시정지, 포커스, 선택 유지 | **PASS** | Escape·닫기·계속하기, 눌린 Escape 반복, 일시정지 중 이동 차단, 수집·위치 보존, 복귀 포커스, 음소거 저장·재시작, 3/3 완료를 실행했다. 모바일 프로필은 `tap()`을 사용했다. [자동 검증](../../tests/ui-composition.spec.ts) · [완료 화면](evidence/after-complete.png) |
| 반응형과 가독성 | **PASS** | 1440×900, 390×844, 320×667, 844×390에서 실제 화면을 캡처했다. 320px 긴 한글·영문 줄바꿈, 가로 넘침, 44px 터치 기준, 모달 배경 잠금을 확인했다. [320px](evidence/after-compact.png) · [320px 모달](evidence/after-pause-compact.png) · [가로 화면](evidence/after-landscape.png) |
| 모션과 모션 감소 | **PASS** | 실제 Web Animations API의 모달 진입 시간이 180ms임을 Chromium 개발·배포, Firefox, WebKit과 모바일 프로필에서 확인했다. Chromium에서 Phaser Tween의 275ms 설정, 실행 중 모션 감소 전환 시 정리, 다음 수집의 점수 정상 갱신도 관찰했다. [모션 대응](figma-map.md#토큰과-모션) |
| 복합 Figma Motion, Rive, UI Showcase | **N/A** | Figma Motion 프리셋 조회와 일시정지 타임라인 유무를 확인했다. 실제 동작은 HTML 모달과 Phaser Tween으로 해결했다. 실제 게임 진입점에 캡처 명령을 연결했다. |
| 실제 캡처 진단과 재렌더 | **PASS** | 흑백에서 보드 경계와 CTA 대비, 블러에서 보드→CTA의 시선 순서, 축소에서 보드와 오른쪽 조작 영역의 분리를 확인했다. 320px 모달 배경 스크롤과 데스크톱 두 열의 하단선, 배포 CSS의 시간 단위 전환을 수정하고 재렌더링했다. [흑백](evidence/after-grayscale.webp) · [블러](evidence/after-blur.webp) · [축소](evidence/after-thumbnail.webp) |
| 고정 버전의 깨끗한 설치와 검증 | **PASS** | Git 스냅샷을 별도 폴더에 풀어 `npm ci`로 178개 패키지를 가져왔다. 린트, 타입 검사, 빌드 및 에셋, 브라우저 38개, RexUI 1개와 확장 통합 점검을 통과했다. Cloud의 기존 브라우저와 WebKit 런타임을 사용했다. JS·CSS gzip 합계 377.0/425 KiB다. 작업본에서도 `npm test` 14개, `npm run test:browsers` 31개를 통과했다. 두 명령은 일부 배포 사례를 공유한다. |
| 실제 모바일 기기 검증 | **PARTIAL** | Linux Cloud에서 Pixel 7 Chromium과 iPhone 13 WebKit 프로필로 입력·동작을 검증했다. 실제 휴대전화의 오디오 재생과 안전 영역은 이번 환경에서 실행할 수 없었다. |

## 화면 증거

| 화면 | 변경 전 | 변경 후 |
|---|---|---|
| 데스크톱 준비 | [캡처](evidence/before-desktop.png) | [캡처](evidence/after-desktop.png) |
| 모바일 준비 | [캡처](evidence/before-mobile.png) | [캡처](evidence/after-mobile.png) |
| 데스크톱 일시정지 | [캡처](evidence/before-pause-desktop.png) | [캡처](evidence/after-pause-desktop.png) |
| 모바일 일시정지 | [캡처](evidence/before-pause-mobile.png) | [캡처](evidence/after-pause-mobile.png) |

기준 화면의 넓은 여백과 분산된 정보에서 출발해 보드를 중심에 놓고 수집 수치, 목적, 조작을 한 패널로 모았다. Into the Breach처럼 플레이판 면적을 우선했고 Pocket Dungeon 사례처럼 수치와 반복 조작을 보드 바깥에 배치했다. 어두운 프레임, 호박색 버튼과 장식 대비를 함께 검토했다. 평가는 브라우저 캡처를 이용한 시각 검수이며, 플레이어 표본에서 측정한 지표는 없다. [상용 레퍼런스와 시안 평가](checkpoints.md#3-상용-레퍼런스와-시안)

## 도구와 재현

기존 Cloud의 Node 24.22.3·npm 11.19.1, Vite, TypeScript, Biome, Playwright 브라우저와 ImageMagick을 재사용했다. 로컬 프로젝트 스킬과 `ui:capture` 명령을 추가했다. 의존성 잠금 파일은 유지했다. 확장 점검은 기존 Phaser 공식 CLI, EasyStar, NavMesh, Jsfxr WAV, Colyseus 루프백, RexUI 입력을 실행했다. 생성 사원 아트 파생본의 출처는 에셋 기록에 남겼다. 유료 결제 또는 권한 확대 없이 작업했다. [툴체인](../toolchain.md) · [에셋 기록](../assets.md)

```sh
cd /workspace/gamedev
npm ci
npm run lint
npm run typecheck
npm run build
npm run check:budget
npm run test:e2e -- --reporter=line
npm run test:extensions
npm run ui:capture -- /tmp/gamedev-ui-captures
```

브라우저가 준비되지 않은 Cloud 세션에서는 기존 `npm run setup:cloud`를 사용한다. `ui:capture`는 Playwright Chromium과 `magick`이 필요하다. `npm run dev`에서 실제 게임을 실행하고, `?renderer=canvas`를 붙이면 Phaser Canvas를 재현한다. 캡처 명령은 안정적인 비교를 위해 Canvas와 모션 감소를 사용한다. 기본 WebGL과 배포 `/preview/` 경로는 자동 테스트가 검증한다.

Vite는 500 kB 이상 압축 전 청크를 경고했고 `npm ci`는 기존 일부 패키지의 수명·설치 스크립트를 경고했다. 잠금 설치, 검증, 사이즈 한도는 모두 통과했다.
