---
name: godot-input-viewport
description: Use to map Godot gameplay actions across keyboard, gamepad and touch, or configure viewport stretch, coordinate mapping and Camera2D presentation. Skip for pixel baseline policy, UI composition and hit-effect timing.
---

# Godot 입력과 뷰포트

- 의미 있는 동작명(`move_left`, `attack` 등)을 Input Map에 만들고 키보드·패드·터치가 같은 액션을 사용하게 한다. 지속 이동은 물리 틱에서 읽고 한 번만 실행하는 입력은 `_unhandled_input`에서 받는다. 메뉴가 소비한 입력을 게임이 재처리하지 않게 한다.
- 모바일의 `TouchScreenButton.action`을 같은 액션으로 연결한다. 드래그 가상 패드는 독립 터치 인덱스를 추적하고 해제·취소·포커스 이탈에서 가상 입력을 해제한다. 동시 터치와 패드 핫플러그도 확인한다.
- 일반 UI의 stretch는 화면비와 레이아웃에 맞춰 결정한다. 픽셀 프로젝트의 논리 해상도, `stretch/mode`와 정수 배율은 [godot-pixel-harness](https://github.com/unhappytree0910-debug/gamedev/blob/codex/game-development-harness/.agents/skills/godot-pixel-harness/SKILL.md)의 기준을 따른다. `Camera2D`의 위치·오프셋은 그 논리 픽셀 좌표계에서 스냅한다. 물리 위치는 분수 정밀도를 유지한다. HUD는 `CanvasLayer`에서 안정적으로 배치한다.
- 아래 예시에서 `$TouchAttack`은 `TouchScreenButton`이고, 공격 입력은 미리 Input Map에 등록한다. 이 Scene은 월드에 두고 별도 HUD를 같은 상태에 연결한다.

```gdscript
extends CharacterBody2D

signal attack_requested
@export var speed: float = 96.0
@onready var touch_attack: TouchScreenButton = $TouchAttack

func _ready() -> void:
    touch_attack.action = &"attack"

func _physics_process(_delta: float) -> void:
    velocity = Input.get_vector(&"move_left", &"move_right", &"move_up", &"move_down") * speed
    move_and_slide()

func _unhandled_input(event: InputEvent) -> void:
    if event.is_action_pressed(&"attack") and not event.is_echo():
        get_viewport().set_input_as_handled()
        attack_requested.emit()
```

## Fail / Reject Conditions

- 한 번 터치했는데 두 번 동작하거나 놓기·창 이탈·재개 뒤에도 입력이 남는다.
- 터치 타깃이 화면 확대·레터박스·회전에서 화면 위치와 어긋난다. 월드 스프라이트나 카메라가 논리 픽셀 경계에서 흔들리고 HUD도 같이 이동한다.
