# Godot 구현 예제

Sprite2D에 flash uniform을 가진 CanvasItem ShaderMaterial을 배치한다. 인스턴스마다 재질을 복제한다.

```gdscript
extends Sprite2D

var flash_material: ShaderMaterial
var flash_tween: Tween

func _ready() -> void:
    flash_material = material.duplicate() as ShaderMaterial
    material = flash_material

func flash_hit(reduced_motion: bool) -> void:
    if flash_tween != null:
        flash_tween.kill()
    flash_material.set_shader_parameter(&"flash", 0.25 if reduced_motion else 1.0)
    flash_tween = create_tween()
    flash_tween.tween_method(
        func(amount: float) -> void: flash_material.set_shader_parameter(&"flash", amount),
        0.25 if reduced_motion else 1.0, 0.0, 0.10
    )
```
