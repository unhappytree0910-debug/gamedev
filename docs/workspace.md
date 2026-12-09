# Gamedev 공통 작업공간

## 작업 위치

Codex Cloud에서 **gamedev**를 선택하고 `/workspace/gamedev`를 시작 폴더로 지정한다. 하네스 원본은 `core/`에서 관리하고, 게임 코드와 엔진별 검증은 해당 프로젝트에서 실행한다.

| 작업 | 작업 폴더 |
| --- | --- |
| 하네스, 자동화, 공통 문서 | `/workspace/gamedev` |
| Afterlight Godot | `/workspace/gamedev/templates/godot4-2d` |
| Phaser 4 유물 수집 | `/workspace/gamedev/templates/phaser4-2d` |
| 생성한 새 게임 | `/workspace/projects/<게임 이름>` |

## 하네스 동기화

`core/skills/{common,godot4,phaser4,pipeline}/`에서 원본 스킬을 수정한다. `core/AGENTS.template.md`는 공통 규칙과 엔진별 섹션을 제공한다. 다음 명령은 Cloud, Linux 또는 macOS의 저장소 루트에서 Python 3.9 이상으로 실행한다.

```sh
python3 scripts/sync_harness.py --engine godot4 --target templates/godot4-2d
python3 scripts/sync_harness.py --engine phaser4 --target templates/phaser4-2d
python3 scripts/sync_harness.py --engine godot4 --target templates/godot4-2d --check
python3 scripts/sync_harness.py --engine phaser4 --target templates/phaser4-2d --check
```

동기화 대상은 `AGENTS.md`, `.agents/skills/`, `.harness-lock.json`이다. 동기화는 대상의 스킬 트리에서 원본에 없는 항목을 제거한다. 프로젝트 고유 스킬을 유지해야 하면 이 트리 밖에 보관한다. 잠금 파일에는 선택한 엔진, 각 배포 파일의 프로젝트 상대 경로와 SHA-256이 들어간다. `--check`는 파일을 수정하지 않고 누락, 내용 변경, 불필요한 스킬 또는 타 엔진 스킬을 발견하면 종료 코드 1을 반환한다. 원본을 바꾼 커밋에는 갱신한 템플릿 파일과 잠금 파일을 함께 포함한다. [Pixelbolt 체크아웃 설정](../vendor/README.md)

## 설치와 검증

```sh
bash scripts/setup-workspace.sh all
bash scripts/verify-workspace.sh all
python3 -m pytest
```

- Godot은 고정된 4.7.2 안정 빌드와 단일 스레드 Web 템플릿을 사용한다. `verify-workspace.sh godot`은 Web 빌드, 네이티브 UI 검사와 Chromium의 네 가지 화면 크기 검사를 실행한다. [Godot 실행과 개별 검증 명령](../templates/godot4-2d/README.md) · [Godot CI](../.github/workflows/godot-verify.yml)
- Phaser는 프로젝트의 `.nvmrc`와 `package-lock.json`을 사용한다. 의존성과 브라우저가 준비되어 있으면 `templates/phaser4-2d`에서 바로 `npm run verify`를 실행할 수 있다. `bash scripts/setup-workspace.sh phaser4 --editors`는 선택형 편집기와 공식 예제도 준비한다. [Phaser 실행과 개별 검증 명령](../templates/phaser4-2d/README.md) · [Phaser CI](../.github/workflows/phaser-verify.yml)
- `bash scripts/verify-starters.sh godot`과 `bash scripts/verify-starters.sh phaser4`는 CI와 같은 새 프로젝트 생성 경로를 검증한다. [모바일 출시 검증](mobile-release.md)

## 새 게임 생성

```sh
bash scripts/new-game.sh godot my-godot-game
bash scripts/new-game.sh phaser4 my-phaser-game
bash scripts/new-game.sh godot signal-relay --example
bash scripts/new-game.sh phaser4 relic-hunt --example
```

생성기는 현재 Git 커밋에서 프로젝트와 하네스를 가져오고, 기본으로 저장소 옆 `projects/`에 결과를 만든다. 세 번째 인자로 다른 상위 폴더를 지정할 수 있다. 생성된 프로젝트의 `README.md`에서 실행·검증 명령을 확인한다.

| 엔진 | 기본 시작점 | `--example` |
| --- | --- | --- |
| Godot | 기본 2D 씬과 단일 스레드 Web 빌드 | Signal Relay의 터치·키보드 조작과 성공·실패·재시작 |
| Phaser 4 | 반응형 캔버스와 시작 화면 검사 | 유물 수집 게임, 원본 에셋, 확장 도구 |

간소화된 시작 파일은 `core/starters/`에 있다. Phaser 유물 수집 예제의 원본은 이전 `Phaser 4 개발 구성 점검` 작업의 `0abba47` 커밋이다.
