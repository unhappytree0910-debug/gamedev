# Gamedev 공통 작업공간

Afterlight는 저장소 루트의 Godot UI 검증 프로젝트다. 기존 Phaser 원본은 `phaser4/`에서 자체 매니페스트, 에셋, 도구와 테스트를 사용한다. Phaser의 최신 이전 작업은 `Phaser 4 개발 구성 점검` 채팅의 `work` 브랜치, 커밋 `0abba47`에 기록되어 있다. 이 체크아웃에서 사용하려면 해당 소스와 잠금 파일을 가져와야 한다.

## Cloud 설치와 검증

```sh
bash tools/setup-workspace.sh godot
bash tools/verify-workspace.sh godot
```

Godot 환경은 현재 빌드와 일치하는 엔진을 재사용한다. 필요 시 공식 Linux x86_64 엔진을 사용자 캐시에 설치한다. 고정된 4.7.2 안정 빌드와 단일 스레드 Web 템플릿은 체크섬으로 검증한다. Web 템플릿은 공식 다운로드의 필요한 ZIP 항목만 가져온다. [고정 버전과 체크섬](../tools/godot-release.json)

Phaser 소스를 가져온 뒤에는 `bash tools/setup-workspace.sh all`로 두 환경을 준비한다. Phaser 의존성은 원본 잠금 파일을 기준으로 `npm ci`를 실행한다. `bash tools/verify-workspace.sh all`은 각 엔진의 실제 빌드와 테스트에 사용한다.

## 새 게임

```sh
bash tools/new-game.sh godot my-godot-game
bash tools/new-game.sh phaser4 my-phaser-game
```

현재 Git 커밋의 템플릿을 저장소 옆 `projects/` 아래 새 폴더로 복사한다. 기본 Godot 프로젝트는 작은 새 씬으로 시작한다. Phaser 템플릿은 원본 프로젝트가 Git에 저장된 후 사용할 수 있다. 새 프로젝트에는 공통 Composition Skill이 포함된다. Phaser 원본에 같은 이름의 스킬이 있으면 원본 프로젝트 스킬이 적용된다.

## 새 Codex Cloud 채팅

소스와 스크립트가 보관된 Git 브랜치를 저장된 `gamedev` 환경에 연결한다. 환경 설정이 제공하는 설치 단계에서 저장소 루트의 `bash tools/setup-workspace.sh all`을 사용한다. 저장된 버전을 선택한 새 채팅에서 빌드와 테스트를 돌리고, Codex의 스킬 선택기에서 `game-ui-composition`을 확인한다. Figma는 연결된 계정의 해당 프로젝트 파일 권한을 사용한다.
