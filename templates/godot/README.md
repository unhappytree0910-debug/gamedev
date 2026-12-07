# Godot 게임 시작점

`project.godot`과 기본 2D 씬 `main.tscn`으로 시작합니다. 에디터와 Web 내보내기 템플릿 버전은 [잠금 파일](tools/godot-release.json)에 있습니다.

```sh
engine=$(python3 tools/install-godot.py)
"$engine" --editor --path .
```

에디터에서 F5로 실행합니다. 중앙 버튼을 누르면 배경색이 바뀝니다. 헤드리스 검사는 `"$engine" --headless --path . -- --smoke`로 실행합니다. Web은 `bash tools/build-web.sh`로 내보내고 `build/web/`을 HTTP로 서빙합니다. 게임 씬과 검증 방법을 추가할 때는 [프로젝트 지침](AGENTS.md)을 참고합니다.
