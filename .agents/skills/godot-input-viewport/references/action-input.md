# Godot 구현 예제

InputMap에 액션을 등록하고 씬의 TouchScreenButton을 연결하는 예제다.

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
