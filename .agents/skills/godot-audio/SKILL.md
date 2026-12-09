---
name: godot-audio
description: Use for Godot 4 AudioBusLayout, AudioServer, AudioStreamPlayer voice pools, or verifying Godot Web audio.
---

# Godot 오디오

채널 계층, 보이스 상한, 변주와 복귀 정책은 [게임 오디오](../gamedev-audio/SKILL.md)를 따른다.

- Audio 패널에서 프로젝트 `AudioBusLayout`을 저장한다. `BGM`, `SFX`, `UI`는 `Master`로 보내고 `AudioStreamPlayer.bus`와 메뉴 컨트롤이 같은 버스를 가리키게 한다. `AudioServer.get_bus_index()`가 음수면 설정 누락으로 처리한다. 사용자 선형 슬라이더는 `linear_to_db()`로 바꿔 `set_bus_volume_db()`에 전달하고 무음은 `set_bus_mute()`로 제어한다. 설정 저장은 [Godot 저장](../godot-data-save/SKILL.md)을 따른다.
- 짧은 비공간 효과는 미리 배치한 `AudioStreamPlayer` 풀에 할당하고 공간 효과는 `AudioStreamPlayer2D`로 재생한다. 재사용할 노드에 `stream`, `bus`, `pitch_scale`, `volume_db`를 지정한다. 클립별 활성 보이스와 중요 큐는 호출 계층에서 분리한다. [GDScript 풀 예제](references/voice-pool.md)
- BGM 소유자가 AutoLoad일 때 씬이 같은 루프를 다시 시작하지 않게 한다. 창 이탈의 임시 정지에는 `stream_paused`를 사용하고 복귀할 때 사용자 음소거를 복원한다. 헤드리스에서는 노드·버스·재시작 상태를 확인한다. 실제 소리, 첫 사용자 제스처 후 Godot Web 재생, 장치 전환·복귀는 대상에서 확인한다.
