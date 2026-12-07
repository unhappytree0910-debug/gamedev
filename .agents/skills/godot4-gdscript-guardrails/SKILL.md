---
name: godot4-gdscript-guardrails
description: Use before adding, editing or reviewing GDScript for parser, type and Godot 4 API compatibility. Skip for scene text wiring, engine execution and gameplay system design.
---

# Godot 4 GDScript 가드레일

공통 하네스는 `4.7.2.stable.official.ed1daf0bf`를 고정한다. 다른 프로젝트에서는 해당 프로젝트의 `project.godot` 기능 태그와 설치 버전을 먼저 확인한다. 고정 버전은 `tools/godot-release.json`과 `godot --version`을 대조한다.

| 피해야 할 패턴 | Godot 4에서 사용할 패턴 |
| --- | --- |
| `KinematicBody2D`, `move_and_slide(velocity)` | `CharacterBody2D.velocity`를 지정하고 인자 없는 `move_and_slide()` 호출 |
| `yield(node, "signal")` | `await node.signal_name` |
| 새 씬에 구형 `TileMap` 작성 | 레이어마다 `TileMapLayer` 사용 |
| `connect("changed", self, "_callback")` | `node.changed.connect(_callback)`와 시그널의 실제 인자 확인 |
| `export var`, `onready var` | `@export`, `@onready` |

`:=`는 타입이 확정된 초기식에 사용한다. JSON·Dictionary·외부 입력은 명시적 `Variant`로 받고 타입·필수 키를 확인한 뒤 변환한다. 주요 매개변수와 반환 타입을 명시한다. 선택 노드는 `get_node_or_null()`로 처리하고, `await` 직후에는 노드 생존과 해당 작업이 아직 유효한지 확인한다.

```gdscript
extends CharacterBody2D

signal arrived(position: Vector2)
@export var speed: float = 96.0

func _ready() -> void:
    arrived.connect(_on_arrived)

func _physics_process(_delta: float) -> void:
    velocity = Input.get_vector(&"ui_left", &"ui_right", &"ui_up", &"ui_down") * speed
    if move_and_slide():
        arrived.emit(global_position)

func _on_arrived(_position: Vector2) -> void:
    velocity = Vector2.ZERO
```

## Fail / Reject Conditions

- 고정 버전의 파서 오류, Godot 3 전용 API, 잘못된 시그널 인자, 검증 없이 `Variant`에서 타입을 추론한 코드가 남는다.
- 캐스팅 실패나 해제된 노드 접근이 정상·오류 경로에서 재현된다. 실행 검증은 [godot-headless-playtest](../godot-headless-playtest/SKILL.md)를 따른다.
