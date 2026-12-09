---
name: godot-headless-playtest
description: Use for Godot 4 headless boot or gameplay checks and for software-rendered scenario captures with input, telemetry and a contact sheet.
---

# Godot 4 플레이테스트

파싱, 씬 구동, 시뮬레이션 판정은 헤드리스로 실행한다. Godot 프로젝트 디렉터리에서 기존 Afterlight UI 검증을 실행하는 예시다.

```bash
godot --headless --editor --import --path .
godot --headless --path . res://tests/ui_showcase.tscn -- --verify-ui
```

새 스크립트의 파싱은 `--headless --check-only --script res://경로.gd`로 검사한다. 씬을 바꿨으면 실제 진입 씬도 구동한다. 시뮬레이션의 시드, 초기 데이터, 입력 틱을 고정하고 종료 코드와 실행 로그, 실패 틱을 남긴다.

## Xvfb에서 화면과 입력 검증

Linux에서 프로젝트에 고정된 Godot 4, Xvfb, xauth, Mesa OpenGL과 Python의 Pillow가 필요하다. 저장소 루트에서 실행한다.

```bash
bash templates/godot4-2d/scripts/run_sensory_playtest.sh
```

스모크 씬에서 `ui_right`로 플레이어를 이동시키고 `_input`, `_unhandled_input`에서 눌림과 떼기를 각각 확인한다. 스크립트는 Xvfb와 소프트웨어 OpenGL, 고정 60 FPS로 실행하고 새 `templates/godot4-2d/build/sensory-playtest/run.*`에 프레임 PNG, `frames_meta.json`, `telemetry.json`, `contact_sheet.png`를 저장한다. 고정 FPS 실행의 `min_fps`는 시뮬레이션 프레임 간격을 나타낸다. 실제 처리량을 측정하려면 고정 FPS 옵션 없이 실행한다.

다른 시나리오는 스크립트에 `scenario.json`, 출력 디렉터리, 선택 사항인 `res://…tscn`을 순서대로 전달한다. 씬을 생략하면 프로젝트 메인 씬을 사용한다. 에셋 임포트가 필요한 프로젝트는 먼저 `godot --headless --editor --import --path templates/godot4-2d`를 실행한다. Godot를 직접 호출할 때는 `--script res://tests/harness_entry.gd -- --harness-scenario=<path> --harness-out=<dir>`를 사용하고 필요하면 `--harness-scene=<res://path>`를 더한다.

## 시나리오와 판정

- `name`은 필수이고 `max_frames` 기본값은 180이다. 프레임 번호는 1부터 시작한다.
- `actions`는 `{"frame": 10, "action": "ui_right", "pressed": true}` 같은 이벤트의 배열이다. 같은 프레임의 이벤트는 배열 순서대로 처리한다. 액션은 Godot Input Map에 있어야 한다.
- `captures`는 `{"frame": 15, "label": "move_start"}` 같은 항목을 최대 9개 담는다. 해당 프레임의 렌더가 끝나면 화면을 저장하고 메타데이터에 해당 프레임의 눌린 시나리오 입력을 기록한다. 스티처를 쓰려면 캡처를 하나 이상 지정한다.
- `assertions`는 마지막 프레임에 평가한다. `{"name": "Player exists", "type": "node_exists", "node": "Player"}`로 노드를 찾고, `{"name": "Player moved", "type": "property", "node": "Player", "property": "position:x", "op": "gt", "value": 64}`로 속성을 비교한다. 경로는 현재 씬 상대 경로이고 `.`는 씬 루트를 가리킨다. `op`는 기본값 `eq`와 `ne`, `lt`, `lte`, `gt`, `gte`를 지원한다.

실패한 어설션, 런타임 오류 또는 고아 노드가 있으면 `telemetry.json`을 기록하고 종료 코드 1을 반환한다. `--headless`에서는 캡처를 요청하지 않은 시나리오만 실행할 수 있다.

`frames_meta.json`과 프레임 PNG는 엔진 공용 도구에 바로 전달할 수 있다. 도구는 배지를 합성하기 전 전체 캡처의 RGB 픽셀을 검사한다. 모든 픽셀이 같은 색이면 종료 코드 1을 반환하며, 의도한 단색 시나리오에는 `--allow-solid`를 전달할 수 있다.

```bash
python3 core/validators/stitch_contact_sheet.py --frames-dir build/captures \
  --meta build/captures/frames_meta.json --out build/captures/contact_sheet.png
pytest tests/contact_sheet/
```
