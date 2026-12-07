---
name: godot-vfx-shaders
description: Use for runtime Godot 2D impact feedback, hitstop presentation, camera shake, GPUParticles2D and CanvasItem shaders. Skip for shader-free UI composition, input coordinate policy, effect asset generation and audio mixing.
---

# Godot 2D VFX와 셰이더

- 적중 판정 시에만 히트스톱을 시작한다. 전투 틱 동결의 소유자와 해제 시점을 정한다. 연출 타이머·입력·카메라는 의도한 시간 축을 사용하게 하고 중복 타격이나 장면 종료 시 복구한다.
- 카메라 흔들림은 프레젠테이션 오프셋에 합성한다. 흔들림을 끝낼 때 기존 카메라 오프셋을 복원한다. 표현용 오프셋은 `create_tween().tween_property(camera, "offset", base_offset, 0.12)`로 복귀시킬 수 있다. 픽셀 위치 스냅은 [godot-input-viewport](../godot-input-viewport/SKILL.md), 시각 기준 캡처는 [godot-pixel-harness](https://github.com/unhappytree0910-debug/gamedev/blob/codex/game-development-harness/.agents/skills/godot-pixel-harness/SKILL.md)를 따른다.
- `GPUParticles2D`에는 필요량·수명·`visibility_rect`를 한정한다. 원샷 재사용에는 `restart()`를 사용한다. 월드 고정 효과와 캐릭터 종속 효과의 좌표계를 구분하고, 대상 렌더러에서 파티클이 작동하는지 확인한다.
- 피격 점멸 셰이더는 `shader_type canvas_item;`에서 기존 `COLOR.a`를 유지한다. 예시의 `flash`는 `uniform float flash : hint_range(0.0, 1.0) = 0.0;`이다. `fragment()`에서 `COLOR.rgb = mix(COLOR.rgb, vec3(1.0), flash);`를 사용한다. 외곽선은 텍셀 크기로 이웃 알파를 읽고, 아틀라스 셀 경계 밖을 샘플링하지 않게 한다.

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

이 씬의 Sprite2D에는 해당 셰이더를 사용하는 `ShaderMaterial`을 배치한다. 인스턴스별 피격 상태가 다른 노드에 전파되지 않도록 복제한다.

## Fail / Reject Conditions

- 재타격·장면 전환 뒤 히트스톱이나 화면 흔들림이 남거나, 흔들림이 입력·충돌·고정 HUD 좌표를 함께 바꾼다.
- 점멸이 투명 픽셀을 채우거나 이웃 아틀라스 셀을 샘플링한다. 렌더러에서 셰이더 오류가 발생하거나 모션 감소 설정이 적용되지 않는다.
