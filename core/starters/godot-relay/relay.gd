extends Control

const ROUTE := [1, 0, 2, 1, 2]
const PAD_ACTIONS := [&"relay_left", &"relay_center", &"relay_right"]
const PLAY_COLOR := Color("#76dac3")
const WIN_COLOR := Color("#89e58a")
const LOSE_COLOR := Color("#ff8d78")

@export var signal_style: StyleBoxFlat
@onready var pads: Array[Button] = [%PadLeft, %PadCenter, %PadRight]
@onready var deadline: Timer = %Deadline
@onready var time_bar: ProgressBar = %TimeBar
@onready var primary: Button = %Primary
@onready var indicator: ColorRect = %Indicator
@onready var progress: Label = %Progress
@onready var feedback: Label = %Feedback

var score := 0
var playing := false


func _ready() -> void:
	for index in range(pads.size()):
		pads[index].pressed.connect(_submit.bind(index))
	primary.pressed.connect(_begin)
	deadline.timeout.connect(_finish.bind(false, "Time is up."))
	time_bar.max_value = deadline.wait_time
	_update_pads()
	primary.grab_focus()


func _process(_delta: float) -> void:
	time_bar.value = deadline.time_left


func _unhandled_key_input(event: InputEvent) -> void:
	if not playing:
		return
	for index in range(PAD_ACTIONS.size()):
		if event.is_action_pressed(PAD_ACTIONS[index]):
			_submit(index)
			get_viewport().set_input_as_handled()
			return


func _begin() -> void:
	score = 0
	playing = true
	deadline.start()
	indicator.color = PLAY_COLOR
	feedback.text = "Match the lit pad."
	primary.text = "Restart relay"
	_update_pads()


func _submit(index: int) -> void:
	if not playing:
		return
	if index != ROUTE[score]:
		_finish(false, "That pad had no signal.")
		return
	score += 1
	if score == ROUTE.size():
		_finish(true, "All signals relayed.")
		return
	_update_pads()


func _finish(won: bool, message: String) -> void:
	playing = false
	deadline.stop()
	indicator.color = WIN_COLOR if won else LOSE_COLOR
	feedback.text = message
	primary.text = "Play again" if won else "Try again"
	_update_pads()
	primary.grab_focus()


func _update_pads() -> void:
	progress.text = "%d / %d signals" % [score, ROUTE.size()]
	for index in range(pads.size()):
		var pad := pads[index]
		var lit: bool = playing and index == ROUTE[score]
		pad.disabled = not playing
		pad.text = ("%d  LIT" if lit else "%d") % (index + 1)
		for style in [&"normal", &"hover", &"pressed"]:
			if lit:
				pad.add_theme_stylebox_override(style, signal_style)
			else:
				pad.remove_theme_stylebox_override(style)
		for color in [&"font_color", &"font_focus_color", &"font_hover_color", &"font_pressed_color"]:
			if lit:
				pad.add_theme_color_override(color, Color("#121827"))
			else:
				pad.remove_theme_color_override(color)
