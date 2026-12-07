extends ColorRect

const READY_COLOR := Color("#203248")
const ACTIVE_COLOR := Color("#315545")


func _ready() -> void:
	$Toggle.pressed.connect(_toggle)
	$Toggle.grab_focus()
	if "--smoke" in OS.get_cmdline_user_args():
		var started := color.is_equal_approx(READY_COLOR)
		$Toggle.pressed.emit()
		var toggled := color == ACTIVE_COLOR
		$Toggle.pressed.emit()
		var passed := started and toggled and color == READY_COLOR
		print("Godot native smoke: ", "PASS" if passed else "FAIL")
		get_tree().quit(0 if passed else 1)


func _toggle() -> void:
	color = READY_COLOR if color == ACTIVE_COLOR else ACTIVE_COLOR
