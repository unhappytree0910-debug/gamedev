extends Node2D

const SHEET = preload("res://assets/probe.png")
const SaveFile = preload("res://src/save_file.gd")
const SEED := 28691
const START := 76.0
const TARGET := 138
const GROUND := 125
const STRIKE_DURATION := 18

@onready var rig := Camera2D.new()
var layout: Dictionary
var x := START
var tick := 0
var attack_age := -1
var impact_tick := -100
var hits := 0
var sparks := PackedVector2Array()


func _ready() -> void:
	layout = JSON.parse_string(FileAccess.get_file_as_string("res://assets/probe.json"))
	add_child(rig)
	rig.make_current()
	_update_camera()
	if "--harness-smoke" in OS.get_cmdline_user_args():
		_smoke.call_deferred()


func _physical_step(direction: float) -> void:
	tick += 1
	if attack_age < 0:
		x = clampf(x + direction * 1.5,20,285)
	else:
		attack_age += 1
		if attack_age == 6 and absf(x - TARGET) <= 26.0:
			hits += 1
			impact_tick = tick
			var random := RandomNumberGenerator.new()
			random.seed = SEED + tick
			sparks.clear()
			for i in 8:
				sparks.append(Vector2(random.randi_range(-11,11),random.randi_range(-12,4)))
		if attack_age >= STRIKE_DURATION:
			attack_age = -1
	_update_camera()
	queue_redraw()


func _physics_process(_delta: float) -> void:
	_physical_step(Input.get_axis("move_left","move_right"))


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("strike") and attack_age < 0:
		attack_age = 0
	elif event.is_action_pressed("restart"):
		reset()


func reset() -> void:
	x = START
	tick = 0
	attack_age = -1
	impact_tick = -100
	hits = 0
	sparks.clear()
	_update_camera()
	queue_redraw()


func _update_camera() -> void:
	var shake := 0
	if tick - impact_tick < 4:
		shake = 2 if tick % 2 == 0 else -2
	rig.position = Vector2(160 + floorf((x - START) / 3.0) + shake,90)
	rig.force_update_scroll()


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
	var flash := Color("#f5df9d") if age < 3 else Color("#8a6759")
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
		phase = mini(cells.size()-1,floori(attack_age / 6.0))
	var cell: Dictionary = cells[phase]
	var feet := Vector2(roundf(x),GROUND)
	draw_rect(Rect2(feet + Vector2(-7,0),Vector2(14,2)),Color("#17262e"))
	draw_texture_rect_region(SHEET,Rect2(feet-pivot,size),Rect2(Vector2(float(cell.x),0),size))
	if age < 8:
		var hand := Vector2(float(layout.sockets.hand[0]),float(layout.sockets.hand[1]))
		var origin := feet-pivot+hand
		for dot in sparks:
			var point := (origin+Vector2(5,0)+dot*(1.0 + age / 8.0)).round()
			draw_rect(Rect2(point,Vector2(2,2)),Color("#ffe0a0"))


func _smoke() -> void:
	set_physics_process(false)
	for i in 30:
		_physical_step(1.0)
	_smoke_input(JOY_BUTTON_A)
	for i in 8:
		_physical_step(0.0)
	var passed := x > START and hits == 1 and spark_is_visible()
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
		print("Starter smoke passed: movement, controller strike, restart, save recovery")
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
