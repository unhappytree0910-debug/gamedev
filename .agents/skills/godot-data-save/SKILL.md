---
name: godot-data-save
description: Use to define Godot balancing Resources, persistent save schemas, validation or migrations. Skip for manual tres reference edits, GDScript style-only changes and audio or UI implementation.
---

# Godot 밸런스 데이터와 저장

- 밸런스는 `class_name`을 가진 커스텀 `Resource`에 타입과 기본값을 둔다. 예를 들어 `extends Resource`에서 `@export_range(1, 999, 1) var max_hp: int = 100`으로 정의한다. 전투 중 변하는 값은 인스턴스 상태에 두고 공유 프리셋을 수정하지 않는다.
- 세이브는 `user://`에 저장한다. JSON은 스키마 버전과 payload를 구분한다. Resource 방식은 앱 내부 데이터만 역직렬화한다. 파싱 성공 이후 필드, 허용 범위와 버전을 검증한다.
- 단일 저장 작성자가 같은 디렉터리의 임시 파일에 쓰고, 오류를 확인한 뒤 파일을 닫아 기존 파일을 원자적 이름 변경으로 교체한다. 실패하면 기존 세이브를 보존한다. 픽셀 스타터의 `src/save_file.gd`가 이 경로를 사용한다. 플랫폼별 교체 동작과 Web의 실제 origin에서 새로고침·재접속을 검사한다.
- 아래 마이그레이션은 v1의 `coins`를 v2의 `credits`로 옮긴다. 반환값이 빈 경우 기존 파일을 보존하고 호출자가 복구·오류 상태를 처리한다.

```gdscript
func decode_save(text: String) -> Dictionary:
    var decoder := JSON.new()
    if decoder.parse(text) != OK:
        return {}
    var parsed: Variant = decoder.data
    if not parsed is Dictionary:
        return {}
    var record: Dictionary = parsed
    var version: Variant = record.get("version")
    var payload: Variant = record.get("data")
    if not payload is Dictionary or not (version is int or version is float):
        return {}
    if version != 1 and version != 2:
        return {}
    var balance: Variant = payload.get("coins" if version == 1 else "credits")
    if not (balance is int or balance is float):
        return {}
    if not is_finite(float(balance)) or balance < 0 or balance > 1_000_000:
        return {}
    if balance != int(balance):
        return {}
    return {"version": 2, "data": {"credits": int(balance)}}
```

## Fail / Reject Conditions

- 미지원 미래 버전·손상·저장 실패에서 마지막으로 읽을 수 있었던 파일을 덮어쓰거나 상태 일부만 커밋한다.
- 옛 저장, 첫 실행, 저장 후 재실행·재접속에서 데이터가 손실된다. 여러 엔티티가 공유 밸런스 리소스를 수정해 서로의 런타임 수치가 바뀐다.
