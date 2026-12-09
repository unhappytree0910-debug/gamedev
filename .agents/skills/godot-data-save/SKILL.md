---
name: godot-data-save
description: Use for typed Godot 4 Resources, user:// persistence with FileAccess and DirAccess, or Godot save regression tests.
---

# Godot 밸런스 데이터와 저장

스키마·이관·복구 정책은 [밸런스 데이터와 저장](../gamedev-data-and-save/SKILL.md)을 따른다.

- 정적 밸런스는 `class_name`을 가진 커스텀 `Resource`에 타입·기본값과 `@export_range`를 둔다. 런타임 값은 노드 또는 인스턴스 데이터에 둔다. 같은 경로의 Resource가 여러 노드에서 공유될 수 있으므로 런타임 수정이 필요한 리소스는 인스턴스용으로 분리한다. Resource 역직렬화는 신뢰된 앱 데이터에만 사용한다.
- `user://`에 저장하고 `JSON.new().parse()`의 반환 코드와 `Variant` 형을 명시적으로 확인한다. 숫자 필드가 float로 역직렬화될 수 있으므로 정수 범위·유한값·정수성을 확인한 뒤 변환한다. [v1/v2 GDScript 예제](references/decode-save.md)
- 픽셀 스타터의 `src/save_file.gd` 경로를 우선 확인한다. `FileAccess`로 대상과 같은 디렉터리의 임시 파일에 쓰고 저장 오류와 flush를 확인한 뒤 닫는다. `DirAccess.rename_absolute()`의 반환 코드와 대상 플랫폼의 교체 보장을 확인한다. 교체 실패를 처리할 때 기존 파일을 먼저 삭제하지 않는다.
- 헤드리스 고정 입력으로 첫 실행, 이전 버전, 손상·미래 버전, 저장 실패 뒤 파일과 상태 보존을 검사한다. Web은 실제 배포 origin에서 저장, 새로고침, 재접속을 확인한다.
