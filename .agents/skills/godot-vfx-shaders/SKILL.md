---
name: godot-vfx-shaders
description: Use for Godot 4 presentation clocks, Camera2D offsets, CanvasItem shaders, GPUParticles2D, or impact Tween implementation.
---

# Godot 2D VFX와 셰이더

히트스톱, 셰이크 감쇠, 가독성과 모션 감소 정책은 [타격 연출](../gamedev-juice-and-vfx/SKILL.md)을 따른다.

- 씬 또는 전투 컨트롤러가 히트스톱을 소유한다. `process_mode`로 멈출 노드와 계속 처리할 노드를 지정한다. `Engine.time_scale`을 변경했다면 이전 값을 저장한다. `SceneTree.create_timer()`의 `ignore_time_scale`과 필요한 경우 `process_always`로 해제 시계를 분리하고 `_exit_tree()`에서도 이전 값을 복원한다.
- `Camera2D.offset`에 연출 오프셋을 합성한다. `create_tween().tween_property(camera, "offset", base_offset, 0.12)` 같은 복귀 경로를 두고 재타격 때 이전 Tween을 `kill()`한다. 픽셀 스냅은 [Godot 입력과 뷰포트](../godot-input-viewport/SKILL.md), 고정 틱 캡처는 픽셀 스타터의 `make visual`을 사용한다.
- `GPUParticles2D`의 `amount`, `lifetime`, `visibility_rect`를 효과 범위에 맞추고 원샷 재사용 시 `restart()`한다. `local_coords`로 월드 고정과 대상 추종을 구분한다. 목표 렌더러에서 컬링과 재생을 확인한다.
- `shader_type canvas_item` 피격 플래시는 `COLOR.rgb = mix(COLOR.rgb, vec3(1.0), flash)`처럼 RGB만 변경한다. 외곽선은 텍셀 크기와 아틀라스 셀 경계를 확인한다. 개별 스프라이트의 강도는 복제한 `ShaderMaterial`에 설정하며 Tween 재시작 때 이전 콜백을 끊는다. [GDScript 플래시 예제](references/hit-flash.md)
- 고정 입력의 시간 배율·오프셋 복구는 헤드리스로, 알파·아틀라스 누출·파티클은 캡처와 목표 렌더러로 확인한다.
