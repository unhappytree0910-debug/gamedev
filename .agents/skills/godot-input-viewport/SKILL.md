---
name: godot-input-viewport
description: Use for Godot 4 InputMap, TouchScreenButton, viewport stretch, Camera2D transforms, or CanvasLayer input placement.
---

# Godot 입력과 뷰포트

동작 매핑, 배율, 입력 버퍼와 코요테 타임의 정책은 [픽셀 표시와 입력](../gamedev-pixel-and-viewport/SKILL.md)을 따른다.

- `project.godot`의 `[input]`과 InputMap에 액션을 등록한다. `_physics_process`에서 `Input.get_vector()`로 이동을 읽고 `CharacterBody2D.velocity`와 `move_and_slide()`에 연결한다. 단발 게임 입력은 `_unhandled_input`에서 echo를 거르고 소비한 이벤트에 `get_viewport().set_input_as_handled()`를 호출한다. 메뉴는 `Control._gui_input`에서 소비할 수 있다.
- `TouchScreenButton.action`을 같은 InputMap 액션에 연결한다. 커스텀 패드는 `InputEventScreenTouch.index`와 `InputEventScreenDrag.index`를 추적한다. `Input.action_press()`로 주입한 액션은 터치 해제·취소와 창 포커스 이탈에서 `Input.action_release()`한다.
- 일반 UI는 `project.godot`의 `display/window/stretch/*`를 화면 설계에 맞춰 설정한다. 픽셀 스타터에서는 함께 설치된 `godot-pixel-harness`의 설정을 적용하고, `Camera2D`의 표시 위치·오프셋을 논리 픽셀 격자에 맞춘다. HUD는 `CanvasLayer`에 두고 월드 포인터는 대상 Viewport와 Canvas의 역변환을 적용한다. 지원 플랫폼의 `DisplayServer.get_display_safe_area()` 화면 좌표를 UI 좌표로 변환하고 노치가 있는 실제 기기에서 확인한다.
- 고정 입력 틱의 판정은 [헤드리스 검증](../godot-headless-playtest/SKILL.md)으로 확인한다. 늘림·레터박스에서 포인터 적중, 회전 뒤 입력 해제, 패드 교체는 실제 창·기기에서 확인한다. [GDScript 예제](references/action-input.md)
