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
| 공통 도구와 Godot 스모크 장면 | 하네스 저장소 루트 | 루트 `gamedev-*`와 Godot 전용 스킬 |
| Phaser 4 작업공간과 스모크 장면 | 하네스 저장소의 `phaser4/` | Phaser 가드레일과 루트 공용 스킬 |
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

- Godot은 고정된 4.7.2 안정 빌드와 단일 스레드 Web 템플릿을 사용한다. 설치 프로그램은 필요한 파일만 받아 체크섬을 확인한다. `verify-workspace.sh godot`은 Web 빌드, 헤드리스 실행과 Chromium의 네 가지 화면 크기에서 입력 검사를 실행한다. 검증에 쓰는 Python 라이브러리와 Chromium은 `tools/setup-web-tests.sh`에서 준비한다. [Godot 버전과 체크섬](../tools/godot-release.json) · [Godot CI](../.github/workflows/godot-verify.yml)
- Phaser는 `.nvmrc`와 `package-lock.json`을 사용한다. `verify-workspace.sh phaser4`는 Cloud 검증과 CI 공통으로 쓰는 `npm run verify`를 실행한다. `bash tools/setup-workspace.sh phaser4 --editors`는 선택형 편집기와 공식 Phaser 예제도 복구한다. [Phaser 제작 도구](../phaser4/docs/toolchain.md) · [Phaser CI](../.github/workflows/phaser-verify.yml)
- `bash tools/verify-starters.sh godot`, `bash tools/verify-starters.sh godot-pixel`, `bash tools/verify-starters.sh phaser4`로 새로 생성된 프로젝트를 확인한다. GitHub의 **Actions → Godot Web verification**에서 브랜치를 지정해 실행하면 픽셀 스타터 검증도 포함된다. Phaser는 **Phaser verification**에서 검증한다. [모바일 출시 검증](mobile-release.md)

CI의 화면·에셋 회귀와 Web 성능 상한, 결과 파일은 [품질 검증](quality-gates.md)을 참고한다.

## 새 게임

공통 하네스 저장소 루트에서 실행한다.

```sh
bash tools/new-game.sh godot my-godot-game
bash tools/new-game.sh godot my-pixel-game --pixel
bash tools/new-game.sh phaser4 my-phaser-game
```

생성 명령은 현재 Git 커밋의 소스를 사용하고, 기본으로 저장소 옆 `projects/`에 결과를 만든다. 세 번째 인자로 다른 상위 폴더를 지정할 수 있다. 생성 후 해당 프로젝트의 `README.md`에서 설치·실행 명령을 확인한다.

Godot과 Phaser 프로젝트에는 [아트 방향서](../templates/design/design/art-direction.md)와 [대표 장면 검토 양식](../templates/design/design/representative-scene.md)이 들어간다. 핵심 플레이가 정해지면 색·글꼴·캐릭터 크기·UI의 시선 우선순위를 적고, 실제 게임 크기의 대표 화면으로 판단한다.

| 엔진 | 기본 시작점 |
| --- | --- |
| Godot | 입력을 확인하는 2D 씬, 고정 엔진, 단일 스레드 Web 내보내기 |
| Phaser 4 | 반응형 픽셀 캔버스, 키보드·터치 스모크, Phaser·TypeScript·Vite |

Godot의 `--pixel`은 Steam을 목표로 하는 2D 픽셀 프로젝트용이다. 별도 게임 폴더에 편집 가능한 스프라이트 예제, 아트 검사, 고정 틱 렌더 기준, 패드·저장 스모크 테스트, Windows·Linux 출시 프리셋과 CI를 만든다. 생성된 폴더에서 `make setup`과 `make verify`를 실행한다. 공통 저장소에서 생성 경로를 점검하려면 `bash tools/verify-starters.sh godot-pixel`을 사용한다. [픽셀 스타터 안내](../templates/godot-pixel/README.md)

픽셀 스타터의 공격 예제는 같은 입력을 정지 캡처와 재생 영상에 사용한다. 생성된 프로젝트에서 `make preview-motion`을 실행하면 효과음이 포함된 영상을 다시 만들 수 있다. [모션 검토 기준](../templates/godot-pixel/design/strike-motion.md) · [예제 영상](../evidence/motion/strike-review.mp4)

## 공통 스킬 버전

생성기는 선택한 엔진의 스킬과 `VERSION`을 복사하고 `.agents/skills-lock.json`에 버전과 원본 Gamedev 커밋을 기록한다.

- **두 엔진 공용** 규칙은 루트 `gamedev-*`에 있다. 에셋 반입·플레이 검수·릴리스 외에 픽셀·뷰포트, 오디오, VFX, 데이터·저장 규칙을 제공한다. 화면 구성은 `game-ui-composition`, 픽셀 원화 제작은 `pixel-asset-foundry`를 사용한다.
- **Godot**에서는 `godot-game-development`가 시스템 경계를 연결한다. 문법·씬·실행은 `godot4-gdscript-guardrails`, `godot-scene-resource-safety`, `godot-headless-playtest`를 사용한다. 세부 기능은 `godot-audio`, `godot-input-viewport`, `godot-vfx-shaders`, `godot-data-save`로 분기한다.
- **Phaser** 스타터에는 엔진 가드레일 5개와 버전, [일반 API 참조](../phaser4/docs/api-ref/INDEX.md)가 복사된다. 하네스에서 `phaser4/`로 작업할 때는 해당 폴더의 `phaser4-*`와 상위 루트의 `gamedev-*`를 조합한다. [호출 기준](workflow-skills.md) · [Phaser 경로 표](../phaser4/AGENTS.md#공통-워크플로-스킬)

공통 절차를 수정할 때는 스킬과 VERSION을 한 커밋에서 바꾼다. 이미 만든 게임은 기록된 커밋과 최신 스킬을 비교한다. 새 절차를 적용할 때 본문과 VERSION을 반영하고 해당 게임의 잠금 기록을 갱신한다.

픽셀 스타터에는 `godot-pixel-harness`의 스킬과 버전도 포함하며, 같은 잠금 파일에 원본 커밋을 기록한다.

기획 결정, PRD 작성, 세션 인수인계는 사용자 범위에서 공통으로 설치할 수 있다. [워크플로 스킬 사용법](workflow-skills.md)

## 검색 범위

루트 [`.rgignore`](../.rgignore)는 Pixelbolt 번들 예제·스키마·문서, Phaser 에셋 라이브러리와 API 아카이브, 검증 증거, Ogg 파일과 임포트 메타 파일을 기본 `rg` 검색에서 제외한다. Phaser 소스와 테스트는 루트와 `phaser4/` 모두에서 검색된다. 숨김 스킬은 검색 경로를 `.agents/skills`로 지정한다.

아카이브는 [API 목차](../phaser4/docs/api-ref/INDEX.md)의 파일을 직접 열거나 정확한 파일명을 `rg`에 전달한다. 여러 API 문서를 검색해야 할 때는 저장소 루트에서 `rg --no-ignore '키워드' phaser4/docs/api-ref/`처럼 검색 범위를 좁혀 제외를 해제한다.
