extends AudioStreamPlayer

const RATE := 22050

var enabled := true
var cues: Dictionary


func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		return
	volume_db = -10.0
	cues = {
		"ready": _tone(340.0,520.0,0.10,0.04),
		"hit": _tone(175.0,55.0,0.17,0.40),
		"miss": _tone(470.0,190.0,0.09,0.19),
	}


func play_cue(cue: String) -> void:
	if enabled and cues.has(cue):
		stream = cues[cue]
		play()


func _tone(start_hz: float, end_hz: float, seconds: float, grit: float) -> AudioStreamWAV:
	var rng := RandomNumberGenerator.new()
	rng.seed = 763
	var count := roundi(RATE * seconds)
	var data := PackedByteArray()
	data.resize(2 * count)
	var angle := 0.0
	for i in count:
		var t := float(i) / count
		var envelope := minf(1.0,t * 34.0) * pow(1.0 - t,2.0)
		angle += TAU * lerpf(start_hz,end_hz,t) / RATE
		var voice := sin(angle) * 0.78 + sin(angle * 2.0) * 0.12
		var sample := lerpf(voice,rng.randf_range(-1.0,1.0),grit) * envelope
		data.encode_s16(i * 2,roundi(sample * 32767.0))
	var wave := AudioStreamWAV.new()
	wave.format = AudioStreamWAV.FORMAT_16_BITS
	wave.mix_rate = RATE
	wave.data = data
	return wave
