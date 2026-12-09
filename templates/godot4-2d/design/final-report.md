# Afterlight UI/UX 파이프라인 구축 보고서

## A. 환경 및 작업 요약

- `Autonomous` 모드로 진행했다. 연결된 `gamedev`에는 원격 브랜치와 커밋이 없었다. 사용자가 이 저장소에 Godot 검증용 UI를 구축하는 범위를 선택했다. Codex Cloud Debian 13의 Godot `4.7.2.stable.official.ed1daf0bf`를 재사용했다.
- Figma Starter의 View seat에서 전용 디자인 초안 생성, 편집, 렌더링, 변수 읽기, 정적 컨텍스트 및 모션 컨텍스트 읽기를 확인했다. 대표 산출물은 경로 선택, 브리핑, 대기열 등록, 비행 기록과 복귀를 다루는 Afterlight 검증 UI다. [Figma 초안](https://www.figma.com/design/yj5yq098rjbwOH1h0WjGzr?node-id=7-76)
- Figma Draw는 Starter에서 제공된다. 이 화면의 환경 아트는 생성 원본을 사용했고, 별도 Draw 벡터 제작이 필요한 그래픽은 없었다. Motion은 공식 문서상 편집 권한과 Full seat가 필요한 공개 베타다. 브리핑 프레임의 MCP 모션 조회는 `nodes: []`를 반환했다. 인게임 입력과 데이터에 묶인 모션은 Godot Tween으로 설계했다. [Starter 기능 범위](https://help.figma.com/hc/en-us/articles/13838684089751-Starter-plan-overview) · [Motion 베타 범위](https://help.figma.com/hc/en-us/articles/4406787442711-What-Figma-features-are-in-beta)

## B. 기존 지침 통합 결과

| 기존 지침과 출처 | 후보 | 판단 | 근거와 검증 |
|---|---|---|---|
| 빈 `gamedev` 체크아웃 | 지속 작업 지침과 프로젝트 Composition Skill | `ADD` | 작업 등급, Figma 기준, 네이티브 우선, 모션과 검증 절차를 추가했다. 실제 Codex `skills/list`에서 경로와 활성 상태를 확인했다. |

[AGENTS.md](../AGENTS.md) · [Composition Skill](../.agents/skills/game-ui-composition/SKILL.md) · [체크포인트](checkpoints.md)

## C. 도구 및 시스템 처리 결과

| 항목 | 처리 | 버전과 검증 |
|---|---|---|
| Godot와 기본 UI 런타임 | `REUSED` | 4.7.2 stable. 실제 씬, 테스트 씬 및 Compatibility Web 내보내기 실행. |
| Figma MCP 연결과 공식 스킬 | `REUSED` | 새 초안에서 읽기, 쓰기, 렌더링과 토큰 조회. |
| 공식 Godot Web 템플릿 | `INSTALLED` | 사용자 캐시의 4.7.2 stable 단일 스레드 debug 및 release 템플릿. ZIP과 웹 빌드 확인. |
| Chromium, Playwright, Pillow, ImageMagick | `REUSED` | Chromium 156, Playwright 1.62.0, Pillow 13.0.0, ImageMagick 7.1.1-43. 실제 캡처와 이미지 진단 실행. |
| 프로젝트 Composition Skill과 검증 스크립트 | `EXTENDED` | 저장소에 추가. 네이티브·웹에서 같은 UI를 검증. |
| Sharp, SVGO, resvg, FFmpeg, Iconify, Rive | `SKIPPED` | 현재 텍스처와 모션은 기존 이미지 도구, SVG가 필요 없는 엔진 UI, Godot Tween으로 충족. |

## D. 구현 및 검증 결과

### 구성과 과업

- 탐사 디렉터리는 `Major`다. 같은 데이터로 목록과 파노라마, 전체 폭 파노라마와 가로 목록, 갤러리와 상세 패널을 비교했다. 독립 리뷰의 관측 가능 점수는 각각 81/95, 66/95, 62/95였으며 좁은 화면 항목은 미검증이었다. 선택된 A의 Mid-Fi는 85/95였다. [UX 의도, 위계, 조작 비용과 상용 사례](../.agents/skills/game-ui-composition/references/expedition-directory.md) · [Checkpoint 2](checkpoints.md)
- 실제 컴포넌트는 Godot `Control`, `Container`, `StyleBox`, `ProgressBar`, `Tween` 기반이다. 경로 선택에서 한 번의 브리핑 행동과 한 번의 확인으로 등록한다. 키보드와 포인터·터치, 선택 상태 보존, 모달 포커스 복귀, 등록 불가 상태, 영어·한국어, 모션 감소를 구현했다.
- 디자인 프레임의 텍스트, 변수와 컴포넌트는 편집 가능하다. `Afterlight / Survey`의 색, 타입, 레이아웃 및 모션 변수 45개가 Godot 토큰의 값과 일치했다. [디자인과 엔진 대응표](figma-map.md)

### 세 가지 비교와 재렌더링

| 비교 | 확인한 내용 |
|---|---|
| Figma → Godot | 데스크톱의 44px 외부 여백, 322px 목록, 32px 열 간격과 대표 이미지 시작 위치를 재현했다. 제목, 선택선, 대조색, CTA와 브리핑 진행률을 대조했다. 엔진은 런타임 폰트 메트릭과 화면 높이에 맞춰 세로 간격을 조정한다. 좁은 CTA는 가로 폭을 활용하며 브리핑의 닫기 버튼은 문구에 맞춰 수축한다. |
| 상용 레퍼런스 → 결과 | 관찰한 지도, 주문과 임무 화면에서 고정 내비게이션, 선택 상세의 점진적 공개, 비교 정보의 위치를 가져왔다. 세 경로의 동일 순서 목록과 원본 풍경으로 구현했다. 실사용 행동은 이 비교의 검증 범위 밖이다. |
| 최초 구현 → 수정 | 웹 초기화의 참·거짓 형변환을 바로잡았다. 처음 표시되던 툴팁과 본문 굵기, 제목과 설명 간격을 조정했다. 별도 리뷰에서 320px 수평 잘림, 모바일 설명문 대비, 위험도·시간 비교 부재를 확인하고 헤더 최소 폭, 텍스트 뒤 명암, 비교 행을 수정했다. 이후 320px 스크롤과 터치로 브리핑을 열었고 재리뷰에서 세 문제의 해소를 확인했다. |

독립 구현 리뷰의 첫 캡처는 83/100이었다. 재리뷰에서 320px 화면의 가로 적합성, CTA 접근, 두 모달 버튼, 영어·한국어 설명문과 경로 비교를 확인했다. 320px의 스크롤바는 카드 가까이 표시되며 검증된 상태에서 본문과 입력 영역을 가리지 않았다. 실제 사용자 테스트와 기기별 노치 환경은 확인 범위 밖이다.

[Figma와 엔진 비교](../evidence/runtime/figma-engine.png) · [초기와 수정 비교](../evidence/runtime/before-after.png) · [흑백·블러·축소와 스켈레톤](../evidence/runtime/composition-diagnostics.png) · [320px 재검증](../evidence/runtime/compact-widths.png) · [데스크톱](../evidence/runtime/desktop.png) · [브리핑](../evidence/runtime/briefing.png) · [한국어](../evidence/runtime/compact-ko.png) · [비행 기록](../evidence/runtime/flight-log.png)

### 실행 결과

| 검증 | 결과 |
|---|---|
| `godot --headless --editor --import --path .` | 가져오기와 스크립트 확인. |
| Headless UI Showcase `--verify-ui` | 25개 검증 통과. 포인터·키보드, 양방향 화면 전환, 선택 상태 유지, 태스크 등록과 중복 방지, 포커스, 모션 중단·재시작, 320px 범위. |
| `bash tools/build-web.sh` | 동작하는 단일 스레드 Web 내보내기. `.pck` 약 4.9 MiB, `.wasm` 약 38 MiB. 테스트 씬과 캡처는 빌드에서 제외. |
| `python3 ../../scripts/verify-web.py` | 1440×900 키보드, 390×844 터치와 한국어 브리핑, 1024×768 화면, 320×667 스크롤과 터치 브리핑 확인. |
| `bash tools/diagnose-layout.sh` | 실제 캡처에서 명도와 시각적 무게를 열어 검토. |

한 번의 Cloud 헤드리스 Chromium 검증에서 로컬 초기화는 2.44초였고 25개 브라우저 애니메이션 프레임 간격의 중앙값은 100.0ms였다. 측정 환경은 테스트용 소프트웨어 렌더링이다. 모바일 하드웨어 성능 기준과 실제 배포 서버는 아직 검증 범위 밖이다.

### Definition of Done

| 항목 | 상태 | 근거 |
|---|---|---|
| Figma 단일 기준과 엔진 역할 | `PASS` | 편집 가능한 프레임, 변수와 대응표. |
| Figma Motion과 MCP 범위 | `PASS` | 정적·모션 읽기 실측. 이 사례의 모션은 네이티브 프리셋. Motion 타임라인 편집은 View seat에서 검증 범위 밖. |
| 모션 프리셋과 실제 상태 | `PASS` | Tween 보간, 중단, 재시작과 모션 감소 테스트. |
| 지침 충돌 | `PASS` | 저장소 감사와 `ADD` 결정 기록. |
| 기존 규칙과 기존 실행 기능 회귀 | `N/A` | 최초 체크아웃에 기존 규칙, 실행 화면과 커밋 부재. |
| 필요 도구 실행과 중복 여부 | `PASS` | 기존 엔진과 도구 재사용, 공식 웹 템플릿 설치 및 실행. |
| Composition Skill 검색과 활용 | `PASS` | `skills/list`에서 `repo`, `enabled: true` 확인. |
| 과업, 위계, 후보와 Mid-Fi | `PASS` | 3개 시안, 독립 평가와 시각적 무게 확인. |
| 구도 진단과 세 가지 비교 | `PASS` | Figma·상용 레퍼런스·첫 렌더 비교, 독립 구현 리뷰와 재검증. |
| 지식과 승인 내역 | `PASS` | 작업 범위 승인과 에이전트의 시안 선정 근거 표기. |
| 재사용 가능한 네이티브 컴포넌트 | `PASS` | 버튼, 경로 카드, 패널, 진행률. |
| UI Showcase 상호작용 | `PASS` | 동일 런타임 컴포넌트의 25개 검증. |
| 렌더 생성과 문제 수정 | `PASS` | 데스크톱·컴팩트 실제 캡처와 320px 재검증. |
| 관련 기능과 Web 빌드 회귀 | `PASS` | 포인터·터치·키보드 입력과 내보내기 실행. |
| 설치 및 재현 문서 | `PASS` | 엔진, 캐시, 실행 명령과 체크포인트. |
| 라이선스, 권한과 비밀 | `PASS` | 생성 에셋 기록, OFL 동봉과 로컬 빌드. |
| 저장소 지침 | `PASS` | `AGENTS.md`와 프로젝트 스킬 연결. |
| 검증 한계와 이용 권한 기록 | `PASS` | 아래 항목 참고. |

## E. 재현 방법 및 제한 사항

- [README](../README.md)의 Godot 실행, 테스트와 웹 내보내기 명령으로 재현한다. 추가 Codex 작업은 `game-ui-composition` 스킬과 [체크포인트](checkpoints.md)에서 재개한다.
- Cloud에서 네 가지 화면비와 두 언어를 확인했다. 실기기 노치, 플랫폼별 패드 탐색, 스크린 리더 동작, 배포 서버와 별도 컴퓨터의 재현은 후속 검증 범위다. 외부 게임 규칙이나 진행 데이터 대신 세 가지 고정 경로 데이터를 사용하는 UI 검증 프로젝트다.
- Figma 원본은 연결된 계정의 디자인 초안이다. 다른 계정이나 팀에서 열려면 해당 파일 권한이 필요하다. 로컬 소스에는 에셋과 동기화 토큰이 포함되어 있다. [에셋과 라이선스](../assets/README.md)
