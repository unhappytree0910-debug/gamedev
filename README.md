# Gamedev 2D 픽셀아트 하네스

Godot과 Phaser로 새 2D 게임을 시작하는 데 필요한 고정 도구 버전, Codex 스킬, 아트 작업 기준, 실행 검증을 제공합니다.

```sh
bash tools/new-game.sh godot my-pixel-game --pixel
bash tools/new-game.sh phaser4 my-web-game
```

생성기가 출력한 폴더에서 프로젝트의 README를 따라 설치하고 검증합니다. Godot 픽셀 스타터는 정수 배율·스프라이트·패드·저장·데스크톱 빌드를 확인할 수 있습니다. Phaser 스타터는 키보드·터치, 캔버스 부팅과 배포 하위 경로를 확인할 수 있습니다. [Godot 픽셀 스타터](templates/godot-pixel/README.md) · [Phaser 작업공간](phaser4/README.md)

하네스 자체를 점검할 때는 저장소 루트에서 실행합니다.

```sh
bash tools/setup-workspace.sh all
bash tools/verify-workspace.sh all
bash tools/verify-starters.sh godot-pixel
```

기본 Godot과 Phaser 스모크 화면에서는 화면의 입력을 한 번 더 실행하면 초기 상태로 돌아옵니다. Web 검증은 화면 크기와 렌더러를 바꿔 같은 입력을 재생합니다. [작업공간 안내](docs/workspace.md) · [공통 작업 지침](AGENTS.md) · [폰트와 라이선스](assets/README.md)

스킬은 루트의 공통 `gamedev-*`, 루트의 Godot 전용 스킬, `phaser4/`의 `phaser4-*`로 구성됩니다. 루트 `.rgignore`는 에셋 라이브러리와 Phaser API 아카이브 같은 참고 자료를 기본 검색에서 제외합니다. [스킬 라우팅](docs/workflow-skills.md#프로젝트-스킬-라우팅) · [검색 범위](docs/workspace.md#검색-범위) · [스킬 품질 게이트](docs/quality-gates.md#스킬-헬스체크)
