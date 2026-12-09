---
name: godot-pixel-harness
description: Use for the Godot 4 pixel-art starter, its import and stretch settings, fixed-tick capture, and desktop or Steam verification.
---

# Godot 픽셀 스타터

공통 배율·피벗 정책은 [픽셀 표시와 입력](../gamedev-pixel-and-viewport/SKILL.md), 적중 타이밍은 [타격 연출](../gamedev-juice-and-vfx/SKILL.md)을 따른다.

- 하네스 루트에서 `bash tools/new-game.sh godot <게임이름> --pixel`로 생성하고 출력 폴더에서 작업한다. `AGENTS.md`, `README.md`와 `.agents/skills-lock.json`의 원본 커밋·스킬 버전을 확인한다. `make setup`으로 잠긴 엔진·템플릿과 아트 도구를 준비한다.
- 픽셀 스타터의 `project.godot` 논리 크기는 `display/window/size/viewport_width` 320, `display/window/size/viewport_height` 180이다. `display/window/stretch/mode`는 `viewport`, `display/window/stretch/scale_mode`는 `integer`, `display/window/stretch/aspect`는 `keep`이다. 게임 크기를 바꿀 때 기준 캡처도 검토한다.
- `art/sprites.json`의 태그·피벗·소켓과 방향별 스트립을 `make art`로 검사한다. 픽셀 아틀라스 임포트는 Lossless·Mipmaps Off, 픽셀 CanvasItem은 `TEXTURE_FILTER_NEAREST`, 비픽셀 원화 CanvasItem은 `TEXTURE_FILTER_LINEAR`를 쓴다.
- 실제 진입 씬·판정으로 시드와 입력 틱을 고정한다. `make visual`에서 960×540·1280×800의 대기·준비·적중·회수를 비교한다. 화면과 diff를 검토한 뒤 승인된 변경만 `make visual-update`로 반영한다. 카메라 구현은 [Godot 입력과 뷰포트](../godot-input-viewport/SKILL.md)를 따른다.
- `make verify`는 헤드리스 검증·네이티브 빌드와 구동을 확인한다. 패드 연결, Steam Deck 표시·절전과 Steam 비공개 브랜치 설치는 실제 대상에서 별도로 확인한다. 로그는 [헤드리스 검증](../godot-headless-playtest/SKILL.md), UI는 [화면 구도](../game-ui-composition/SKILL.md)를 따른다.
- 픽셀 원화와 후처리는 [Foundry](../pixel-asset-foundry/SKILL.md), 절차형 JSON은 Pixelbolt에 맡긴다. 비픽셀 원화는 Foundry의 `generate_gpt_image26.py --mode hq-direct` 응답 PNG를 그대로 보관한다.
