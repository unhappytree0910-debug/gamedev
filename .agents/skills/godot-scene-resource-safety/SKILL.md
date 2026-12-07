---
name: godot-scene-resource-safety
description: Use to edit or review serialized Godot scenes and resources, including tscn, tres, ext_resource, sub_resource and UID references. Skip for pure GDScript API review, data schema design and gameplay QA planning.
---

# Godot 씬과 리소스 무결성

- 텍스트 편집은 기존 속성·노드 연결 변경과 구조가 작은 안정된 씬에 사용한다. 반복·조건에 따라 런타임에 달라지는 노드 구성은 스크립트나 `PackedScene.instantiate()`로 조립한다. 복잡한 직렬화 배열, 상속 씬 오버라이드, 대량 리소스 이동은 에디터 또는 `ResourceSaver`를 사용한다.
- `ExtResource("id")`와 `SubResource("id")`가 해당 파일의 정확한 선언을 가리키는지 확인한다. ID는 파일 안에서 고유하고 작성 시 기존 번호·이름을 유지한다. 외부 의존성과 서브리소스를 선언한 뒤 사용한다.
- `uid://`는 에디터가 생성한 매핑과 경로가 일치하는지 확인한다. UID를 임의 생성하거나 기존 파일에서 복제하지 않는다. 파일 이동은 에디터를 우선하며 `.gd.uid`를 동반하고 임포트에서 검증한다. `.godot/` 캐시는 Git에서 제외한다.
- 변경한 씬과 해당 씬을 인스턴스화하는 실제 진입 씬을 로드한다. 다음 예시는 `build/`에 생성하는 임시 검증 스크립트다. 콜라이더나 오디오 같은 특정 동작은 별도 스모크에서 확인한다.

```gdscript
extends SceneTree

func _initialize() -> void:
    var packed := load("res://main.tscn") as PackedScene
    if packed == null:
        push_error("Main scene could not be loaded")
        quit(1)
        return
    var instance := packed.instantiate()
    var valid := instance != null
    if valid:
        instance.free()
    quit(0 if valid else 1)
```

임포트 뒤 `"$engine" --headless --path . --script res://build/check_scene.gd`로 실행한다. 실제 장면 부팅 명령은 [godot-headless-playtest](../godot-headless-playtest/SKILL.md)를 따른다.

## Fail / Reject Conditions

- 누락된 경로, 참조 유형 불일치, 중복 ID, 끊긴 노드 경로, 잘못된 UID 경고, 임포트·로드 오류가 남는다.
- 에디터 캐시가 없는 실행에서 실패하거나 리소스 참조가 의도와 다른 파일로 해석된다.
