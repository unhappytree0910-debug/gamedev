# Gamedev 공통 작업공간

## 새 Codex Cloud 채팅의 시작 위치

Cloud 환경에서 **gamedev**를 선택하고 작업 폴더를 **`/workspace/gamedev`**로 지정한다. 해당 환경은 [Gamedev 저장소](https://github.com/unhappytree0910-debug/gamedev)의 `main`을 이 위치에 체크아웃한다. 첫 요청이나 명령의 작업 폴더도 아래 위치로 지정한다.

| 작업 | 작업 폴더 | 해당 위치에서 찾는 스킬 |
| --- | --- | --- |
| 공통 도구 및 Afterlight Godot | `/workspace/gamedev` | `game-ui-composition`, `godot-game-development` |
| 기존 Phaser 4 유물 수집 예제 | `/workspace/gamedev/phaser4` | Phaser 공식·프로젝트 스킬과 상위 저장소 스킬 |
| 생성한 새 게임 | `/workspace/projects/<게임 이름>` | 복사된 공통 스킬과 해당 엔진 스킬 |

첫 요청에 붙여넣을 예시

> `gamedev` Cloud에서 `/workspace/gamedev`를 시작 폴더로 사용해. 기존 Phaser 예제를 작업할 때는 `/workspace/gamedev/phaser4`, 새 게임은 생성된 그 프로젝트 폴더에서 진행해.

대상 폴더의 `AGENTS.md`, 변경할 코드와 테스트, 관련 스킬 항목부터 확인한다. Figma 원본을 대조해야 할 때는 연결된 계정의 파일 권한을 사용한다.

## 설치와 검증

개발 중에는 변경에 맞는 검사부터 실행한다. Minor UI는 영향받는 상태와 화면 크기를 실행 화면에서 확인한다.

| 엔진 | 개발 중 | Cloud 전체 검증 |
| --- | --- | --- |
| Godot · 저장소 루트 | `godot --headless --path . res://tests/ui_showcase.tscn -- --verify-ui` | `bash tools/verify-workspace.sh godot` |
| Phaser · `phaser4/` | `npm run lint`, `npm run assets:check`, `npm test` 중 변경에 해당하는 검사 | 저장소 루트에서 `bash tools/verify-workspace.sh phaser4` |

릴리스와 브라우저·렌더러·모바일 입력 변경에는 해당 엔진의 전체 검증을 실행한다. Godot은 Web 빌드, 네이티브 검사와 Chromium의 네 가지 화면 크기를 검증한다. 네이티브 검사의 기본 제한은 60초이며 `GAMEDEV_GODOT_NATIVE_TIMEOUT`으로 조정할 수 있다. Phaser의 `npm run verify`는 린트, 빌드, 용량, 브라우저 매트릭스와 확장을 검증한다. 두 엔진을 함께 검사할 때는 저장소 루트에서 `bash tools/verify-workspace.sh all`을 실행한다. [Godot 검증](../README.md#검증과-웹-빌드) · [Phaser 검증](../phaser4/docs/quality.md) · [모바일 출시 검증](mobile-release.md)

도구를 먼저 준비해야 할 때는 저장소 루트에서 `bash tools/setup-workspace.sh godot` 또는 `bash tools/setup-workspace.sh phaser4`를 실행한다. Godot은 고정된 4.7.2 안정 빌드와 단일 스레드 Web 템플릿을 사용하며 필요한 다운로드의 체크섬을 확인한다. Phaser는 첫 실행이나 `package.json`, `package-lock.json`, Node 버전이 바뀔 때 npm 의존성을 설치한다. 현재 Playwright 버전의 실행 파일이 누락되거나 손상된 경우 해당 브라우저를 설치하거나 복구한다. `bash tools/setup-workspace.sh phaser4 --editors`는 선택형 편집기와 공식 Phaser 예제도 복구한다. [Godot 버전과 체크섬](../tools/godot-release.json) · [Phaser 제작 도구](../phaser4/docs/toolchain.md)

새로 생성된 프로젝트는 `bash tools/verify-starters.sh godot` 또는 `bash tools/verify-starters.sh phaser4`로 확인한다. [Godot CI](../.github/workflows/godot-verify.yml) · [Phaser CI](../.github/workflows/phaser-verify.yml)

## 새 게임과 예제

```sh
cd /workspace/gamedev
bash tools/new-game.sh godot my-godot-game
bash tools/new-game.sh phaser4 my-phaser-game
bash tools/new-game.sh godot signal-relay --example
bash tools/new-game.sh phaser4 relic-hunt --example
bash tools/new-game.sh godot my-pixel-game --pixel-art
bash tools/new-game.sh phaser4 my-pixel-web-game --pixel-art
```

생성 명령은 현재 Git 커밋의 소스를 사용하고, 기본으로 저장소 옆 `projects/`에 결과를 만든다. 세 번째 인자로 다른 상위 폴더를 지정할 수 있다. 생성 후 해당 프로젝트의 `README.md`에서 설치·실행 명령을 확인한다.

| 엔진 | 기본 시작점 | `--example` |
| --- | --- | --- |
| Godot | 기본 2D 씬, 고정 엔진 설치, 단일 스레드 Web 빌드 | Signal Relay의 터치·숫자 키, 시간 제한, 성공·실패·재시작 |
| Phaser 4 | 반응형 캔버스, Phaser·TypeScript·Vite와 시작 화면 스모크 검사 | 유물 수집 게임의 조작·완료·재시작, 원본 에셋과 확장 도구 |

`--pixel-art`는 320 × 180 논리 해상도, 정수 화면 배율, 최근접 이웃 필터와 픽셀 정렬이 설정된 시작점을 만든다. Godot은 `project.godot`, Phaser는 `src/display.ts`에서 기준 해상도를 조정할 수 있다. 타일과 에셋은 게임마다 [공통 픽셀 격자](../.agents/skills/game-ui-composition/SKILL.md#픽셀아트)에 맞춰 제작한다. `verify-starters.sh`는 두 엔진의 픽셀아트 시작점도 검증한다.

[루트의 Afterlight UI 예제](../README.md) · [Phaser 유물 수집](../phaser4/README.md) · [공통 생성 명령](../tools/new-game.sh)

Phaser 유물 수집 예제의 원본은 이전 `Phaser 4 개발 구성 점검` 작업의 `0abba47` 커밋이다.

## 공통 스킬 버전

`game-ui-composition`의 [VERSION](../.agents/skills/game-ui-composition/VERSION)을 스킬과 함께 관리한다. 생성기는 스킬 본문과 버전 파일을 복사하고 새 게임의 `.agents/skills-lock.json`에 **스킬 버전**과 **Gamedev Git 커밋**을 남긴다. Godot 프로젝트에는 실무 스킬도, Phaser 프로젝트에는 해당 버전의 공식 스킬도 함께 들어간다.

공통 절차를 수정할 때는 스킬과 VERSION을 한 커밋에서 바꾼다. 이미 만든 게임은 기록된 커밋과 최신 스킬을 비교한다. 새 절차를 적용할 때 본문과 VERSION을 반영하고 해당 게임의 잠금 기록을 갱신한다.
