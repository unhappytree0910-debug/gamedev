# Gamedev 공통 작업공간

## 체크아웃과 첫 검증

최신 하네스는 [Gamedev 저장소의 codex/game-development-harness 브랜치](https://github.com/unhappytree0910-debug/gamedev/tree/codex/game-development-harness)에 있다. 새 Codex Cloud 작업이나 Linux·WSL에서 이 브랜치를 체크아웃한 저장소 루트를 작업 폴더로 선택한다. 아래 명령은 하네스 전용 폴더를 만든다. 이미 해당 브랜치를 체크아웃했다면 그 폴더에서 설치부터 실행한다.

```sh
git clone --branch codex/game-development-harness https://github.com/unhappytree0910-debug/gamedev.git gamedev-workspace
cd gamedev-workspace
bash tools/install-workflow-skills.sh
bash tools/verify-starters.sh godot-pixel
```

마지막 명령은 임시 픽셀 프로젝트를 생성하고, 잠긴 도구·아트 의존성을 설치한 뒤 렌더·입력·저장·네이티브 빌드를 검증한다. Linux의 시스템 패키지와 uv 준비 방법은 [픽셀 스타터 안내](../templates/godot-pixel/README.md)를 따른다. 실제 게임 개발은 생성기가 출력한 새 게임 폴더에서 시작한다.

| 작업 | 작업 폴더 | 해당 위치에서 찾는 스킬 |
| --- | --- | --- |
| 공통 도구 및 Afterlight Godot | 하네스 저장소 루트 | `game-ui-composition`, `godot-game-development` |
| 기존 Phaser 4 유물 수집 예제 | 하네스 저장소의 `phaser4/` | Phaser 공식·프로젝트 스킬과 상위 저장소 스킬 |
| 생성한 새 게임 | 생성기가 출력한 폴더 | 복사된 공통 스킬과 해당 엔진 스킬 |

첫 요청에 붙여넣을 예시

> GitHub `unhappytree0910-debug/gamedev`의 `codex/game-development-harness` 브랜치를 하네스 루트로 사용해. 새 게임은 생성기가 출력한 별도 폴더에서 작업해.

Figma는 연결된 계정의 파일 권한을 사용한다. 첫 실행에 도구가 필요하면 아래 설치를 실행한다.

## 설치와 검증

공통 하네스 저장소 루트에서 실행한다.

```sh
bash tools/setup-workspace.sh all
bash tools/verify-workspace.sh all
```

- Godot은 고정된 4.7.2 안정 빌드와 단일 스레드 Web 템플릿을 사용한다. 설치 프로그램은 필요한 파일만 받아 체크섬을 확인한다. `verify-workspace.sh godot`은 Afterlight Web 빌드, 네이티브 검사와 Chromium의 네 가지 화면 크기 검사를 실행한다. 검증에 쓰는 Python 라이브러리와 Chromium은 `tools/setup-web-tests.sh`에서 준비한다. [Godot 버전과 체크섬](../tools/godot-release.json) · [Godot CI](../.github/workflows/godot-verify.yml)
- Phaser는 `.nvmrc`와 `package-lock.json`을 사용한다. `verify-workspace.sh phaser4`는 Cloud 검증과 CI 공통으로 쓰는 `npm run verify`를 실행한다. `bash tools/setup-workspace.sh phaser4 --editors`는 선택형 편집기와 공식 Phaser 예제도 복구한다. [Phaser 제작 도구](../phaser4/docs/toolchain.md) · [Phaser CI](../.github/workflows/phaser-verify.yml)
- `bash tools/verify-starters.sh godot`, `bash tools/verify-starters.sh godot-pixel`, `bash tools/verify-starters.sh phaser4`로 새로 생성된 프로젝트를 확인한다. GitHub의 **Actions → Godot Web verification**에서 브랜치를 지정해 실행하면 픽셀 스타터 검증도 포함된다. Phaser는 **Phaser verification**에서 검증한다. [모바일 출시 검증](mobile-release.md)

## 새 게임과 예제

공통 하네스 저장소 루트에서 실행한다.

```sh
bash tools/new-game.sh godot my-godot-game
bash tools/new-game.sh godot my-pixel-game --pixel
bash tools/new-game.sh phaser4 my-phaser-game
bash tools/new-game.sh godot signal-relay --example
bash tools/new-game.sh phaser4 relic-hunt --example
```

생성 명령은 현재 Git 커밋의 소스를 사용하고, 기본으로 저장소 옆 `projects/`에 결과를 만든다. 세 번째 인자로 다른 상위 폴더를 지정할 수 있다. 생성 후 해당 프로젝트의 `README.md`에서 설치·실행 명령을 확인한다.

Godot과 Phaser 프로젝트에는 [아트 방향서](../templates/design/design/art-direction.md)와 [대표 장면 검토 양식](../templates/design/design/representative-scene.md)이 들어간다. 핵심 플레이가 정해지면 색·글꼴·캐릭터 크기·UI의 시선 우선순위를 적고, 실제 게임 크기의 대표 화면으로 판단한다. [Afterlight 작성 예시](../design/representative-scene-example.md)

| 엔진 | 기본 시작점 | `--example` |
| --- | --- | --- |
| Godot | 기본 2D 씬, 고정 엔진 설치, 단일 스레드 Web 빌드 | Signal Relay의 터치·숫자 키, 시간 제한, 성공·실패·재시작 |
| Phaser 4 | 반응형 캔버스, Phaser·TypeScript·Vite와 시작 화면 스모크 검사 | 유물 수집 게임의 조작·완료·재시작, 원본 에셋과 확장 도구 |

Godot의 `--pixel`은 Steam을 목표로 하는 2D 픽셀 프로젝트용이다. 별도 게임 폴더에 편집 가능한 스프라이트 예제, 아트 검사, 고정 틱 렌더 기준, 패드·저장 스모크 테스트, Windows·Linux 출시 프리셋과 CI를 만든다. 생성된 폴더에서 `make setup`과 `make verify`를 실행한다. 공통 저장소에서 생성 경로를 점검하려면 `bash tools/verify-starters.sh godot-pixel`을 사용한다. [픽셀 스타터 안내](../templates/godot-pixel/README.md)

픽셀 스타터의 공격 예제는 같은 입력을 정지 캡처와 재생 영상에 사용한다. 생성된 프로젝트에서 `make preview-motion`을 실행하면 효과음이 포함된 영상을 다시 만들 수 있다. [모션 검토 기준](../templates/godot-pixel/design/strike-motion.md) · [예제 영상](../evidence/motion/strike-review.mp4)

[루트의 Afterlight UI 예제](../README.md) · [Phaser 유물 수집](../phaser4/README.md) · [공통 생성 명령](../tools/new-game.sh)

Phaser 유물 수집 예제의 원본은 이전 `Phaser 4 개발 구성 점검` 작업의 `0abba47` 커밋이다.

## 공통 스킬 버전

`game-ui-composition`의 [VERSION](../.agents/skills/game-ui-composition/VERSION)을 스킬과 함께 관리한다. 생성기는 스킬 본문과 버전 파일을 복사하고 새 게임의 `.agents/skills-lock.json`에 **스킬 버전**과 **Gamedev Git 커밋**을 남긴다. Godot 프로젝트에는 실무 스킬도, Phaser 프로젝트에는 해당 버전의 공식 스킬도 함께 들어간다.

공통 절차를 수정할 때는 스킬과 VERSION을 한 커밋에서 바꾼다. 이미 만든 게임은 기록된 커밋과 최신 스킬을 비교한다. 새 절차를 적용할 때 본문과 VERSION을 반영하고 해당 게임의 잠금 기록을 갱신한다.

픽셀 스타터에는 `godot-pixel-harness`의 스킬과 버전도 포함하며, 같은 잠금 파일에 원본 커밋을 기록한다.

기획 결정, PRD 작성, 세션 인수인계는 사용자 범위에서 공통으로 설치할 수 있다. [워크플로 스킬 사용법](workflow-skills.md)
