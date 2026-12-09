extends Node2D

var player_x := 96.0
var input_events := 0
var unhandled_events := 0


func _input(event: InputEvent) -> void:
	if event.is_action("ui_right"):
		input_events += 1


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action("ui_right"):
		unhandled_events += 1


func _physics_process(delta: float) -> void:
	if Input.is_action_pressed("ui_right"):
		player_x += 240.0 * delta
		queue_redraw()


func _draw() -> void:
	var center_y := floorf(get_viewport_rect().size.y / 2.0)
	draw_rect(Rect2(32, center_y - 36, 560, 72), Color("#253f52"))
	draw_rect(Rect2(32, center_y + 28, 560, 8), Color("#597b89"))
	for x in range(64, 570, 64):
		draw_rect(Rect2(x, center_y + 44, 4, 8), Color("#597b89"))
	draw_rect(Rect2(roundf(player_x), center_y - 12, 32, 32), Color("#f1b75b"))
	draw_rect(Rect2(roundf(player_x) + 20, center_y - 6, 8, 8), Color("#332533"))
