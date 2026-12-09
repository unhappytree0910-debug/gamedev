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

Figma는 연결된 계정의 파일 권한을 사용한다. 첫 실행에 도구가 필요하면 아래 설치를 실행한다.

## 설치와 검증

```sh
cd /workspace/gamedev
bash tools/setup-workspace.sh all
bash tools/verify-workspace.sh all
```

- Godot은 고정된 4.7.2 안정 빌드와 단일 스레드 Web 템플릿을 사용한다. 설치 프로그램은 필요한 파일만 받아 체크섬을 확인한다. `verify-workspace.sh godot`은 Afterlight Web 빌드, 네이티브 검사와 Chromium의 네 가지 화면 크기 검사를 실행한다. 검증에 쓰는 Python 라이브러리와 Chromium은 `tools/setup-web-tests.sh`에서 준비한다. [Godot 버전과 체크섬](../tools/godot-release.json) · [Godot CI](../.github/workflows/godot-verify.yml)
- Phaser는 `.nvmrc`와 `package-lock.json`을 사용한다. `verify-workspace.sh phaser4`는 Cloud 검증과 CI 공통으로 쓰는 `npm run verify`를 실행한다. `bash tools/setup-workspace.sh phaser4 --editors`는 선택형 편집기와 공식 Phaser 예제도 복구한다. [Phaser 제작 도구](../phaser4/docs/toolchain.md) · [Phaser CI](../.github/workflows/phaser-verify.yml)
- `bash tools/verify-starters.sh godot` 또는 `bash tools/verify-starters.sh phaser4`로 새로 생성된 프로젝트를 확인한다. 엔진별 CI에서도 이 명령을 실행한다. 웹 출시 기준과 기록 방식은 [모바일 출시 검증](mobile-release.md)에 있다.

## 새 게임과 예제

```sh
cd /workspace/gamedev
bash tools/new-game.sh godot my-godot-game
bash tools/new-game.sh phaser4 my-phaser-game
bash tools/new-game.sh godot signal-relay --example
bash tools/new-game.sh phaser4 relic-hunt --example
```

생성 명령은 현재 Git 커밋의 소스를 사용하고, 기본으로 저장소 옆 `projects/`에 결과를 만든다. 세 번째 인자로 다른 상위 폴더를 지정할 수 있다. 생성 후 해당 프로젝트의 `README.md`에서 설치·실행 명령을 확인한다.

| 엔진 | 기본 시작점 | `--example` |
| --- | --- | --- |
| Godot | 기본 2D 씬, 고정 엔진 설치, 단일 스레드 Web 빌드 | Signal Relay의 터치·숫자 키, 시간 제한, 성공·실패·재시작 |
| Phaser 4 | 반응형 캔버스, Phaser·TypeScript·Vite와 시작 화면 스모크 검사 | 유물 수집 게임의 조작·완료·재시작, 원본 에셋과 확장 도구 |

[루트의 Afterlight UI 예제](../README.md) · [Phaser 유물 수집](../phaser4/README.md) · [공통 생성 명령](../tools/new-game.sh)

새 게임의 화면 설계는 생성된 프로젝트의 `AGENTS.md`와 공통 스킬에서 시작한다. 플레이 중 가장 오래 보는 장면의 구도와 입력에 대한 반응은 공통 스킬에 정의하고, 엔진별 구현 방식은 프로젝트 문서에 기록한다. [game-ui-composition](../.agents/skills/game-ui-composition/SKILL.md)

- Godot Signal Relay는 화면 방향에 맞춰 넓게 배치한 패드, 상단 타이머와 진행도, 보드 위 결과 카드를 보여 준다. [프로젝트 안내](../templates/godot-relay/README.md) · [실행 검수와 기준 캡처](#signal-relay-실행-검수)
- Phaser 유물 수집은 와이드 보드, 가장자리 HUD, 하단 조작과 일시정지를 보여 준다. [프로젝트 사례와 화면](../phaser4/docs/ui-pipeline/relic-hunt.md#현재-플레이-화면)
- Afterlight 탐사 디렉터리는 플레이 전 임무 선택과 비교를 보여 준다. [임무 선택과 비교](../.agents/skills/game-ui-composition/references/expedition-directory.md)

Phaser 유물 수집 예제의 원본은 이전 `Phaser 4 개발 구성 점검` 작업의 `0abba47` 커밋이다.

### Signal Relay 실행 검수

- 이전 플레이 캡처의 세 패드와 상단 HUD를 기준으로 삼았다. 플레이 중 타이머와 진행도가 패드를 가리지 않았고, 결과가 뜰 때 마지막 입력의 패드 표시만 사라졌다. 결과 카드의 중앙 배치를 유지하고 입력을 받은 패드의 테두리와 텍스트를 남겨 카드가 열려도 입력 결과를 함께 읽을 수 있게 했다. [이전 플레이](../evidence/runtime/before-motion-review/relay-playing-portrait.webp) · [이전 결과](../evidence/runtime/before-motion-review/relay-complete.webp) · [현재 세로 성공](../evidence/runtime/relay-complete.webp) · [현재 가로 오입력](../evidence/runtime/relay-missed-landscape.webp)
- Chromium 세로 390×844에서 `2`와 `1`을 연속 입력해 두 모션 설정의 표시를 비교했다. 입력 직후 누른 패드가 `SENT`로, 다음 패드가 `LIT`으로 바뀌는 동일한 전환을 확인했다. 프레임은 패드 라벨 영역을 발췌했으며, 시간은 첫 입력을 기준으로 표시했다. 데스크톱과 모바일 두 방향에서 같은 성공 경로와 오입력·재시작도 검수했다. [연속 프레임](../evidence/runtime/relay-motion-sequence.webp) · [데스크톱](../evidence/runtime/relay-playing-desktop.webp) · [세로](../evidence/runtime/relay-playing-portrait.webp) · [가로](../evidence/runtime/relay-playing-landscape.webp)

## 시각 레퍼런스 선택

사용자가 레퍼런스를 고르는 작업은 기준 캡처와 후보를 제시하고, 선택한 방향과 검수 기준을 프로젝트 문서에 기록하는 순서로 진행한다. 공통 스킬은 후보 선정과 비교 절차를 제공한다. Godot과 Phaser 스타터에서 같은 절차를 사용하고, 화면별 결정과 실행 캡처는 각 프로젝트에서 관리한다. [공통 절차](../.agents/skills/game-ui-composition/SKILL.md#사용자가-고르는-시각-레퍼런스) · [첫 Phaser 선택 기록](../phaser4/docs/ui-pipeline/portrait-references.md)

## 공통 스킬 버전

`game-ui-composition`의 [VERSION](../.agents/skills/game-ui-composition/VERSION)을 스킬과 함께 관리한다. 생성기는 스킬 본문과 버전 파일을 복사하고 새 게임의 `.agents/skills-lock.json`에 **스킬 버전**과 **Gamedev Git 커밋**을 남긴다. 스타터 검증은 생성한 프로젝트의 본문·버전 파일과 잠금 기록을 원본과 대조한다. Godot 프로젝트에는 실무 스킬도, Phaser 프로젝트에는 해당 버전의 공식 스킬도 함께 들어간다.

공통 절차를 수정할 때는 스킬과 VERSION을 한 커밋에서 바꾼다. 이미 만든 게임은 기록된 커밋과 최신 스킬을 비교한다. 새 절차를 적용할 때 본문과 VERSION을 반영하고 해당 게임의 잠금 기록을 갱신한다.
