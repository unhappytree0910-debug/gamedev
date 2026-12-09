# Godot 구현 예제

v1의 coins를 v2의 credits로 이관한다. 빈 결과는 복구 상태로 처리하고 원본을 보존한다.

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
