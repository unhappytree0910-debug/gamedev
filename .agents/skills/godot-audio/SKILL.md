---
name: godot-audio
description: Use for Godot audio buses, music and SFX playback, mixing, voice pools or playback variation. Skip for source asset licensing, visual effects and persistence schemas.
---

# Godot 오디오

- 에디터의 Audio 패널에서 프로젝트 `AudioBusLayout`을 저장한다. `BGM`과 `SFX`는 `Master`로 보낸다. 플레이어 분류와 UI 볼륨 제어가 같은 버스를 사용하게 한다. 설정 저장은 [godot-data-save](../godot-data-save/SKILL.md)에 위임한다.
- 반복 호출되는 짧은 효과는 미리 배치한 `AudioStreamPlayer`를 풀로 쓴다. 공간 효과는 `AudioStreamPlayer2D`를 사용한다. 아래 예시는 풀이 가득 차면 새 효과를 건너뛴다. 중요한 큐는 별도 채널을 가진다.
- 음 높이·볼륨 변형은 재생할 보이스마다 적용한다. 연출 RNG는 게임 판정의 RNG와 분리한다. 기준 검토 영상은 같은 시드를 사용한다.

```gdscript
extends Node

@onready var voices: Array[Node] = $SfxPool.get_children()
var cue_rng := RandomNumberGenerator.new()

func play_sfx(clip: AudioStream) -> bool:
    if clip == null:
        return false
    for node in voices:
        var voice := node as AudioStreamPlayer
        if voice == null or voice.playing:
            continue
        voice.bus = &"SFX"
        voice.stream = clip
        voice.pitch_scale = cue_rng.randf_range(0.95, 1.05)
        voice.volume_db = cue_rng.randf_range(-9.0, -6.0)
        voice.play()
        return true
    return false
```

## Fail / Reject Conditions

- SFX/BGM 컨트롤이 다른 버스를 변경하거나 동시 효과 재생이 이전 재생을 의도치 않게 중단한다.
- 클리핑, 재시작 후 중복 재생, Web의 첫 사용자 제스처 이후 무음, 또는 음소거·일시정지·장치 복귀 오류가 대상에서 재현된다.
