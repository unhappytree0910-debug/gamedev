---
name: godot-pixel-harness
description: Scaffold and verify new Godot 4 projects for 2D pixel-art desktop and Steam games. Use for reproducible tools, editable sprites, deterministic captures, controller and save smoke checks, or native builds. Skip for action mapping, runtime Camera2D implementation and headless diagnosis.
---

# Godot 픽셀아트 개발 하네스

1. 공통 Gamedev 저장소에서 `bash tools/new-game.sh godot <게임이름> --pixel`로 게임 폴더를 만든다. 이미 생성한 프로젝트는 그 폴더에서 작업한다. `AGENTS.md`와 `README.md`에서 현재 버전과 검증 목표를 확인한다. `.agents/skills-lock.json`에는 공통 저장소 커밋과 스킬 버전이 있다.
2. `make setup`으로 잠긴 엔진·템플릿과 아트 도구를 준비하고 `make verify`를 한 번 실행한다. 새 게임의 첫 플레이 가능한 흐름을 정한 뒤, 샘플 장면의 입력·판정·재시작을 그 흐름으로 교체한다. 난수 시드와 시뮬레이션 틱을 기록하며 실제 씬과 판정 로직으로 확인한다.
3. 승인한 스프라이트 자세를 고정 캔버스, 팔레트와 발 피벗의 기준으로 삼는다. 방향별 모션은 한 스트립에서 작업한다. 편집본의 태그와 피벗·소켓은 `art/sprites.json`으로 확인하며 `make art`를 사용한다. 실루엣, 발 고정과 개별 타격 포즈를 게임 크기로 재생해 검토한다.
4. `make visual`로 준비·적중·회수 구간과 두 화면 크기를 검사한다. 기준 이미지가 달라진 경우 실제 화면과 차이 이미지를 확인한 뒤 의도한 변경에 한해 `make visual-update`를 실행한다. 씬별 VFX는 동일한 월드 좌표와 카메라 투영을 사용한다. UI 가독성은 게임의 실제 UI와 목표 화면에서 별도로 검증한다.
5. `make verify`에서 자동 테스트·네이티브 빌드와 실행을 확인한다. 패드 연결, Steam Deck 실제 화면과 절전, Steam 비공개 브랜치 설치는 실제 대상으로 확인한다. 테스트에 사용한 렌더러·해상도·플랫폼과 남은 실기기 검증을 함께 적는다.

## 픽셀 표시 규격

- 스타터의 논리 해상도는 320×180, `window/stretch/mode`는 `viewport`, `window/stretch/scale_mode`는 `integer`, 화면비는 `keep`이다. 프로젝트에 맞춰 논리 해상도를 고정하고 3배·4배 정수 배율과 레터박스에서 검토한다. 카메라 구현과 입력 좌표는 [godot-input-viewport](../godot-input-viewport/SKILL.md)를 따른다.
- 자동 실행과 에러 확인은 [godot-headless-playtest](../godot-headless-playtest/SKILL.md), 화면 구성은 [game-ui-composition](../game-ui-composition/SKILL.md)를 따른다.

## 에셋 유형별 생성

- 2D 픽셀 스프라이트·타일·VFX 요청에는 [`$pixel-asset-foundry`](../pixel-asset-foundry/SKILL.md)를 우선 호출한다. Pixelbolt는 절차형 JSON 레시피 제작에 사용한다.
- 비픽셀 일러스트·배경·포트레이트·고해상도 UI 요청에는 `generate_gpt_image26.py --mode hq-direct`로 최고 품질 원화를 요청하고 응답 PNG를 후처리 없이 저장한다.

Godot 픽셀 아틀라스는 Import에서 무손실 압축과 밉맵 끔을 확인하고, 해당 CanvasItem은 `TEXTURE_FILTER_NEAREST`를 지정한다. 비픽셀 원화의 CanvasItem은 `TEXTURE_FILTER_LINEAR`를 사용한다.
