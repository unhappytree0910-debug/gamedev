# Godot 구현 예제

SfxPool에 AudioStreamPlayer를 배치한다. 이 예제의 풀은 가득 차면 요청을 건너뛴다. 같은 큐별 상한과 중요 큐 예약은 호출자가 관리한다.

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
