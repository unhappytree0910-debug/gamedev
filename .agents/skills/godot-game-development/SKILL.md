---
name: godot-game-development
description: Implement and verify gameplay in Godot 4 and GDScript. Use for scenes, input actions, signals, movement, save data, and native or Web exports.
---

# Godot 게임 개발

1. 대상 폴더의 `project.godot`과 실행 씬을 확인한다. 프로젝트에 고정된 엔진과 내보내기 템플릿을 함께 사용한다. 새 기능은 입력에서 결과까지 실행할 수 있는 작은 씬이나 기존 게임 루프에서 시작한다.
2. 씬이나 노드가 수명 주기와 엔진 호출을 소유하도록 둔다. 장면마다 독립적으로 필요한 데이터는 `Resource`나 명시적으로 전달하는 상태에 둔다. UI에 점수·상태 변경을 알릴 때 신호를 쓰고, 재진입·재시작에서 중복 연결과 오래된 콜백을 확인한다.
3. 키보드·패드는 Input Map의 의미 있는 동작명으로 읽고, 터치 버튼은 같은 동작을 호출한다. 지속 이동은 `_physics_process`에서 처리한다. UI가 입력을 먼저 소비하도록 하고 게임 처리에는 `_unhandled_input`이나 `_unhandled_key_input`을 사용한다. 창 이탈, 일시정지, 재시작에서 눌린 입력이 남는지 확인한다.
4. 저장이 필요하면 `user://`에 스키마 버전을 기록하고 이전 버전·손상 파일·처음 실행을 처리한다. 교체 직전까지 이전 저장을 유지한다. Web 저장은 실제 방문 URL에서 새로고침·재접속 후 복구를 시험한다.
5. 에디터 임포트, 헤드리스 실행 또는 게임 테스트, 실제 대상 빌드를 차례대로 검증한다. Web은 Compatibility와 프로젝트의 스레드 설정을 확인한 뒤 브라우저에서 화면이 뜨고 의도한 키보드·터치 동작이 반영되는지 시험한다. 브라우저 콘솔 오류와 조작 전후 화면을 남긴다.
6. 첫 플레이에서 조작, 목표, 성공 또는 실패, 재시작을 이어서 실행한다. 변경한 규칙·입력·저장 상태에 맞춰 테스트를 고른다. 화면 설계는 `game-ui-composition`, 검증 명령은 프로젝트의 `AGENTS.md`와 실행 문서를 따른다.

[Godot 입력 이벤트](https://docs.godotengine.org/en/stable/tutorials/inputs/inputevent.html) · [저장 데이터](https://docs.godotengine.org/en/stable/tutorials/io/saving_games.html) · [Web 내보내기](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html)

## 에셋 유형별 생성

- 2D 픽셀 스프라이트·타일·VFX 요청에는 [`$pixel-asset-foundry`](../pixel-asset-foundry/SKILL.md)를 우선 호출한다. Pixelbolt는 절차형 JSON 레시피 제작에 사용한다.
- 비픽셀 일러스트·배경·포트레이트·고해상도 UI 요청에는 `generate_gpt_image26.py --mode hq-direct`로 최고 품질 원화를 요청하고 응답 PNG를 후처리 없이 저장한다.

Godot 픽셀 아틀라스는 Import에서 무손실 압축과 밉맵 끔을 확인하고, 해당 CanvasItem은 `TEXTURE_FILTER_NEAREST`를 지정한다. 비픽셀 원화의 CanvasItem은 `TEXTURE_FILTER_LINEAR`를 사용한다.
