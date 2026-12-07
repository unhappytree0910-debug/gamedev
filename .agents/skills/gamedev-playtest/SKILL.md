---
name: gamedev-playtest
description: Use to design or run a gameplay acceptance pass across input methods, renderers, accessibility and performance. Skip for GDScript parse diagnosis, visual composition decisions and release publishing.
---

# 공통 플레이테스트

- 대표 흐름에 시작, 핵심 입력, 성공·실패, 복구·재시작을 포함한다. 게임에 저장이 있으면 새 세션과 이전 데이터 복구를 시험한다.
- 화면 상태와 입력 수단을 실제 게임 크기에서 확인한다. 대상 기기, 해상도, 브라우저, 렌더러, 커밋, 입력과 재현 결과를 기록한다.
- 자동 결과와 실기기 결과를 구분해 `design/quality-review.md`에 남긴다. 하네스의 스모크 상한과 출시 목표는 각각 [품질 검증](https://github.com/unhappytree0910-debug/gamedev/blob/codex/game-development-harness/docs/quality-gates.md)과 [모바일 출시 검증](https://github.com/unhappytree0910-debug/gamedev/blob/codex/game-development-harness/docs/mobile-release.md)을 따른다.

## Godot 4

- 실제 씬의 입력, 판정, 화면 상태와 산출물을 같은 재현 입력으로 확인한다. 헤드리스 명령, 자동 시뮬레이션과 로그 확인은 [godot-headless-playtest](https://github.com/unhappytree0910-debug/gamedev/blob/codex/game-development-harness/.agents/skills/godot-headless-playtest/SKILL.md)로 위임하고, Godot 프로젝트에 복사된 `.agents/skills/godot-headless-playtest/SKILL.md`를 먼저 사용한다.
- 실제 창의 패드·터치와 목표 해상도는 해당 프로젝트에서 별도로 실행한다.

## Phaser 4

- 하네스의 `phaser4/`에서 `npm test`로 개발·배포 Chromium 경로를 확인한다. Firefox·WebKit·모바일과 빌드 용량을 포함할 때는 `npm run verify`를 사용한다.
- Canvas/WebGL 중 지원하는 경로에서 포인터·키보드·터치와 배포 하위 경로를 시험한다. 독립 스타터에서는 README의 Playwright 명령을 따른다.
