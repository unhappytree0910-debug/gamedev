extends Node2D

const SHEET = preload("res://assets/probe.png")
const SaveFile = preload("res://src/save_file.gd")
const StrikeAudio = preload("res://src/probe_audio.gd")
const StrikeHud = preload("res://src/probe_hud.gd")
const SEED := 28691
const START := 76.0
const TARGET := 138
const GROUND := 125
const CONTACT_AT := 6
const RECOVERY_AT := 12
const STRIKE_DURATION := 18
const HITSTOP := 3
const ACTIVE_REACH := 26.0

@onready var rig := Camera2D.new()
@onready var strike_audio := StrikeAudio.new()
@onready var hud := StrikeHud.new()
var layout: Dictionary
var x := START
var tick := 0
var attack_age := -1
var impact_tick := -100
var hits := 0
var sparks := PackedVector2Array()
var hitstop_left := 0
var reduced_motion := false
var last_cue := ""
var cue_tick := -1


func _ready() -> void:
	layout = JSON.parse_string(FileAccess.get_file_as_string("res://assets/probe.json"))
	add_child(rig)
	rig.make_current()
	add_child(strike_audio)
	var screen := CanvasLayer.new()
	add_child(screen)
	screen.add_child(hud)
	_update_presentation()
	if "--harness-smoke" in OS.get_cmdline_user_args():
		_smoke.call_deferred()


func _physical_step(direction: float) -> void:
	tick += 1
	var direction_input := clampf(direction,-1.0,1.0)
	if hitstop_left > 0:
		hitstop_left -= 1
	elif attack_age < 0:
		x = clampf(x + direction_input * 1.5,20,285)
	else:
		attack_age += 1
		if attack_age == CONTACT_AT:
			if in_range():
				_hit_target()
			else:
				_play_cue("miss")
		if attack_age >= STRIKE_DURATION:
			attack_age = -1
	_update_presentation()


func in_range() -> bool:
	return x <= TARGET and TARGET - x <= ACTIVE_REACH


func _hit_target() -> void:
	hits += 1
	impact_tick = tick
	hitstop_left = HITSTOP
	var random := RandomNumberGenerator.new()
	random.seed = SEED + tick
	sparks.clear()
	for i in 8:
		sparks.append(Vector2(random.randi_range(-11,11),random.randi_range(-12,4)))
	_play_cue("hit")


func _play_cue(cue: String) -> void:
	last_cue = cue
	cue_tick = tick
	strike_audio.play_cue(cue)


func _physics_process(_delta: float) -> void:
	_physical_step(Input.get_axis("move_left","move_right"))


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("strike") and attack_age < 0:
		attack_age = 0
		_play_cue("ready")
		_update_presentation()
	elif event.is_action_pressed("restart"):
		reset()
	elif event.is_action_pressed("reduced_motion"):
		reduced_motion = not reduced_motion
		_update_presentation()


func reset() -> void:
	x = START
	tick = 0
	attack_age = -1
	impact_tick = -100
	hits = 0
	hitstop_left = 0
	last_cue = ""
	cue_tick = -1
	sparks.clear()
	strike_audio.stop()
	_update_presentation()


func _phase() -> String:
	if attack_age < 0:
		return "ready"
	if attack_age < CONTACT_AT:
		return "windup"
	if attack_age >= RECOVERY_AT:
		return "recovery"
	return last_cue


func _update_presentation() -> void:
	var shake := Vector2.ZERO
	var age := tick - impact_tick
	if age < 5 and not reduced_motion:
		shake = [Vector2(3,-1),Vector2(-2,0),Vector2(2,1),Vector2(-1,0),Vector2(1,0)][age]
	rig.position = Vector2(160 + floorf((x - START) / 3.0),90) + shake
	rig.force_update_scroll()
	hud.show_phase(_phase(),hits,reduced_motion)
	queue_redraw()


func _draw() -> void:
	if layout.is_empty():
		return
	draw_rect(Rect2(-64,-48,448,284),Color("#12232d"))
	for i in range(-1,11):
		var column := i * 32
		draw_rect(Rect2(column+3,53 + i%3*6,20,68),Color("#172b37"))
		draw_rect(Rect2(column,GROUND+1,32,56),Color("#223943"))
		draw_rect(Rect2(column+2,GROUND+4,27,3),Color("#3a545b"))
		draw_rect(Rect2(column+9,GROUND+19,14,2),Color("#2c4650"))
	var age := tick - impact_tick
	var flash := Color("#f5df9d") if age < (1 if reduced_motion else 3) else Color("#8a6759")
	var range_color := Color("#71b9a3") if in_range() else Color("#526e71")
	draw_rect(Rect2(TARGET-ACTIVE_REACH,GROUND+5,ACTIVE_REACH,1),range_color)
	draw_rect(Rect2(TARGET-ACTIVE_REACH,GROUND+3,1,5),range_color)
	draw_rect(Rect2(TARGET-4,GROUND-16,8,17),Color("#141c27"))
	draw_rect(Rect2(TARGET-3,GROUND-15,6,12),flash)
	draw_rect(Rect2(TARGET-7,GROUND-12,14,4),flash)
	draw_rect(Rect2(TARGET-6,GROUND,12,2),Color("#5b544a"))

	var pivot := Vector2(float(layout.pivot[0]),float(layout.pivot[1]))
	var size := Vector2(float(layout.size[0]),float(layout.size[1]))
	var key := "idle" if attack_age < 0 else "strike"
	var cells: Array = layout.clips[key]
	var phase := floori(tick / 8.0) % cells.size()
	if attack_age >= 0:
		phase = 0 if attack_age < CONTACT_AT else (1 if attack_age < RECOVERY_AT else 2)
	var cell: Dictionary = cells[phase]
	var feet := Vector2(roundf(x),GROUND)
	draw_rect(Rect2(feet + Vector2(-7,0),Vector2(14,2)),Color("#17262e"))
	draw_texture_rect_region(SHEET,Rect2(feet-pivot,size),Rect2(Vector2(float(cell.x),0),size))
	if attack_age >= 0 and attack_age < CONTACT_AT:
		var cue_width := (attack_age + 1) * 2
		draw_rect(Rect2(feet + Vector2(-6,-20),Vector2(cue_width,2)),Color("#8affd1"))
	if age < 8:
		var origin := Vector2(TARGET - 4,GROUND - 11)
		if not reduced_motion:
			for dot in sparks:
				var point := (origin + dot * (1.0 + age / 6.0)).round()
				draw_rect(Rect2(point,Vector2(2,2)),Color("#ffe0a0"))
		if age < (1 if reduced_motion else 3):
			var contact := Vector2(TARGET - 8,GROUND - 10)
			draw_rect(Rect2(contact + Vector2(-4,0),Vector2(9,1)),Color("#fff0ae"))
			draw_rect(Rect2(contact + Vector2(0,-4),Vector2(1,9)),Color("#fff0ae"))


func _smoke() -> void:
	set_physics_process(false)
	for i in 30:
		_physical_step(1.0)
	_smoke_input(JOY_BUTTON_A)
	for i in 8:
		_physical_step(0.0)
	var passed := x > START and hits == 1 and spark_is_visible()
	passed = passed and attack_age == CONTACT_AT and hitstop_left == 1 and last_cue == "hit"
	_smoke_input(JOY_BUTTON_Y)
	_smoke_input(JOY_BUTTON_A)
	for i in CONTACT_AT:
		_physical_step(0.0)
	passed = passed and hits == 0 and last_cue == "miss" and hitstop_left == 0
	_smoke_input(JOY_BUTTON_Y)
	_smoke_input(JOY_BUTTON_X)
	for i in 30:
		_physical_step(1.0)
	var camera_before_hit := rig.position
	_smoke_input(JOY_BUTTON_A)
	for i in CONTACT_AT:
		_physical_step(0.0)
	passed = passed and reduced_motion and hits == 1 and hitstop_left == HITSTOP
	passed = passed and rig.position == camera_before_hit and hud.phase == "hit"
	for i in STRIKE_DURATION:
		_physical_step(0.0)
	passed = passed and hits == 1 and attack_age == -1 and hud.phase == "ready"
	_smoke_input(JOY_BUTTON_A)
	for i in CONTACT_AT:
		_physical_step(0.0)
	passed = passed and hits == 2 and hud.phase == "hit"
	_smoke_input(JOY_BUTTON_Y)
	var path := "user://harness-smoke-%d.json" % OS.get_process_id()
	passed = passed and SaveFile.write(path,{"hits":2}) == OK
	passed = passed and SaveFile.write(path,{"hits":5}) == OK
	passed = passed and int(SaveFile.read(path).get("hits",0)) == 5
	DirAccess.remove_absolute(path)
	var broken := FileAccess.open(path,FileAccess.WRITE)
	if broken != null:
		broken.store_string("{truncated")
		broken.close()
	passed = passed and SaveFile.read(path).is_empty()
	DirAccess.remove_absolute(path)
	passed = passed and x == START and hits == 0 and attack_age == -1
	if passed:
		print("Starter smoke passed: movement, hitstop, miss, reduced motion, repeat strike, controller restart, save recovery")
	else:
		push_error("Starter smoke failed")
	get_tree().quit(0 if passed else 1)


func _smoke_input(button: JoyButton) -> void:
	for down in [true,false]:
		var event := InputEventJoypadButton.new()
		event.button_index = button
		event.pressed = down
		get_viewport().push_input(event,true)


func spark_is_visible() -> bool:
	return not sparks.is_empty() and tick - impact_tick < 8
