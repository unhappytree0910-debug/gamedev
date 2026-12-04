# Gamedev 공통 작업공간

Afterlight는 저장소 루트의 Godot UI 검증 프로젝트다. `phaser4/`는 이전 `Phaser 4 개발 구성 점검` 채팅의 `work` 브랜치 커밋 `0abba47`에서 가져온 유물 수집 프로젝트다. 원본 실행 코드, 잠금 파일, 에셋과 Phaser 전용 스킬을 사용한다. 두 프로젝트의 화면 설계 절차는 루트 `game-ui-composition`에 모았고, Phaser 사례는 프로젝트 문서에 남겼다. [Godot 프로젝트](../README.md) · [Phaser 프로젝트](../phaser4/README.md) · [Phaser 설계 사례](../phaser4/docs/ui-pipeline/relic-hunt.md)

## Cloud 설치와 검증

```sh
bash tools/setup-workspace.sh all
bash tools/verify-workspace.sh all
```

Godot 환경은 현재 빌드와 일치하는 엔진을 재사용한다. 필요 시 공식 Linux x86_64 엔진을 사용자 캐시에 설치한다. 고정된 4.7.2 안정 빌드와 단일 스레드 Web 템플릿은 체크섬으로 검증한다. Web 템플릿은 공식 다운로드의 필요한 ZIP 항목만 가져온다. [고정 버전과 체크섬](../tools/godot-release.json)

Phaser 설치는 `.nvmrc`의 Node 24.22.1과 원본 `package-lock.json`을 사용한다. Cloud에 정확한 Node 버전이 필요하면 공식 Linux x86_64 배포본을 사용자 캐시에 내려받아 체크섬으로 확인한다. Phaser 원본의 설치 스크립트가 npm 의존성과 Chromium·Firefox·WebKit을 준비한다. `all`, `godot`, `phaser4` 중 필요한 범위를 지정할 수 있다. `bash tools/setup-workspace.sh phaser4 --editors`는 기존 선택형 편집기와 공식 Phaser 예제도 복구한다. [Phaser 제작 도구](../phaser4/docs/toolchain.md)

## 새 게임

```sh
bash tools/new-game.sh godot my-godot-game
bash tools/new-game.sh phaser4 my-phaser-game
```

현재 Git 커밋의 템플릿을 저장소 옆 `projects/` 아래 새 폴더로 복사한다. Godot 프로젝트는 기본 씬과 Web 내보내기 설정으로 시작한다. Phaser 프로젝트는 작동하는 유물 수집 샘플과 엔진별 도구로 시작하고, 새 이름을 npm 매니페스트와 잠금 파일에 적용한다. 두 프로젝트에 공통 Composition Skill이 포함된다. 생성된 Phaser 프로젝트에서는 `npm run setup:cloud`와 `npm run dev`를 사용한다.

## 새 Codex Cloud 채팅

저장된 `gamedev` 환경은 이 저장소의 `main`을 `/workspace/gamedev`에 연결한다. 환경 설정의 설치 단계 또는 새 작업공간의 첫 설정에서 아래 명령을 사용한다. Figma는 연결된 계정의 해당 프로젝트 파일 권한을 사용한다.

```sh
cd /workspace/gamedev
bash tools/setup-workspace.sh all
```

새 작업공간에서 Cloud 설치 단계가 아직 실행되지 않았다면 `AGENTS.md`의 초기화 절차에 따라 작업에 필요한 엔진을 준비한다. 게시된 설정을 선택한 새 채팅에서 `bash tools/verify-workspace.sh all`을 실행한다. Codex의 스킬 선택기에서 루트 `game-ui-composition`을 확인하고, `phaser4/`에서 `gamedev-playtest`와 엔진 스킬이 검색되는지 확인한다.
