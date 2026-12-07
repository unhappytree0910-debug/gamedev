# Gamedev

Godot와 Phaser 4의 공통 개발 작업공간이다. 최신 하네스는 `codex/game-development-harness` 브랜치에 있다. 새 Cloud 채팅이나 로컬 작업에서는 해당 브랜치를 체크아웃한 저장소 루트에서 시작한다. [체크아웃·설치·스타터 안내](docs/workspace.md) · [Phaser 4 유물 수집](phaser4/README.md) · [모바일 출시 검증](docs/mobile-release.md)

새 Steam용 2D 픽셀아트 게임은 `bash tools/new-game.sh godot my-game --pixel`로 시작한다. 자동 검증과 에셋 편집 원본이 새 프로젝트에 함께 들어간다. [픽셀 게임 개발 하네스](templates/godot-pixel/README.md)

## Afterlight Godot UI/UX 파이프라인

Godot에서 탐사 경로를 고르고 브리핑을 열어 비행 기록에 등록하는 UI 검증 프로젝트다. 영어·한국어, 키보드·포인터·터치 입력, 기존 선택 유지, 모션 감소를 지원한다. 등록 상태는 실행 세션에 유지된다.

## 실행

Cloud에서 확인한 엔진은 **Godot 4.7.2 stable**이다. Godot에서 `project.godot`을 열고 F5로 실행하거나 저장소 루트에서 아래 명령을 실행한다. 엔진과 프로젝트에 포함된 에셋으로 기본 UI를 실행할 수 있다.

```sh
godot --editor --path .
godot --path .
```

경로를 클릭하거나 ↑ / ↓로 선택한다. **Open briefing** 또는 Enter로 브리핑을 열고, **Queue expedition**으로 대기열에 등록한다. **Flight log**에서 기록을 확인할 수 있다. Esc는 브리핑 또는 비행 기록에서 복귀한다. 헤더에서 표시 언어와 모션 설정을 전환한다.

## 스킬과 Figma 동기화

- 저장소에서 시작한 Codex 대화의 스킬 선택기 또는 `$game-ui-composition`으로 UI 설계 절차를 적용한다. Codex `skills/list`에서 `repo` 범위와 활성 상태를 확인했다. [Composition Skill](.agents/skills/game-ui-composition/SKILL.md)
- 씬, GDScript, 입력, 저장과 내보내기는 `$godot-game-development`에서 시작한다. [Godot 실무 스킬](.agents/skills/godot-game-development/SKILL.md)
- 화면과 컴포넌트를 수정할 때 Figma의 관련 프레임과 `Afterlight` 변수를 읽고, 변경된 시각 토큰을 `ui/design_tokens.json`에 동기화한다. 입력, 레이아웃 적응과 데이터 상태는 네이티브 Godot 컴포넌트가 처리한다. [Figma 원본](https://www.figma.com/design/yj5yq098rjbwOH1h0WjGzr?node-id=7-76) · [구현 대응표](design/figma-map.md)
- 다른 환경에서는 공식 Figma MCP에 로그인한 뒤 같은 파일의 접근 권한을 확인한다. 오프라인에서는 저장소의 토큰, 에셋, 캡처로 현재 구현을 실행할 수 있다. [Figma MCP 연결 안내](https://help.figma.com/hc/en-us/articles/32132100833559-Get-started-with-the-Figma-MCP-server)

## 검증과 웹 빌드

```sh
godot --headless --editor --import --path .
godot --path . res://tests/ui_showcase.tscn
godot --headless --path . res://tests/ui_showcase.tscn -- --verify-ui
```

`UI Showcase`는 실제 화면의 동일 컴포넌트를 사용한다. 자동 테스트는 포인터와 키 입력, 탐사 데이터 연동, 포커스 복원, 애니메이션 취소·재시작, 중복 방지와 한국어 전환을 검사한다.

웹 빌드는 같은 버전의 공식 Godot Web 내보내기 템플릿을 사용한다. Godot 편집기의 **Editor → Manage Export Templates**에서 해당 버전의 템플릿을 준비한다. 단일 스레드 Compatibility Web 프리셋을 사용한다. [Godot Web 내보내기 안내](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html)

```sh
bash tools/build-web.sh
python3 -m http.server --directory build/web 3000
```

`build/web/`은 정적 웹 빌드다. `licenses/`를 포함해 제공한다. 배포 시 `.wasm`을 `application/wasm`으로 제공하는 서버를 사용한다.

아래 명령은 고정된 Python 브라우저 도구를 준비하고, Web 빌드와 네이티브 검사, Chromium의 포인터·키보드·터치 검사까지 실행한다. GitHub CI도 같은 명령을 사용한다. 캡처 후 ImageMagick으로 흑백, 블러, 축소본을 만들 수 있다.

```sh
bash tools/verify-workspace.sh godot
bash tools/diagnose-layout.sh
```

[최종 검증 보고서](design/final-report.md) · [체크포인트와 재개 기록](design/checkpoints.md) · [에셋 출처와 라이선스](assets/README.md) · [에이전트 지침](AGENTS.md)
