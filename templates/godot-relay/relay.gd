extends Control

const ROUTE := [1, 0, 2, 1, 2]
const PAD_ACTIONS := [&"relay_left", &"relay_center", &"relay_right"]
const PLAY_COLOR := Color("#76dac3")
const WIN_COLOR := Color("#89e58a")
const LOSE_COLOR := Color("#ff8d78")
const SIGNAL_INK := Color("#121827")
const RECEIPT_INK := Color("#e5f2fc")
const PAD_STYLES := [&"normal", &"hover", &"pressed", &"disabled"]
const PAD_COLORS := [&"font_color", &"font_focus_color", &"font_hover_color", &"font_pressed_color"]

@export var signal_style: StyleBoxFlat
@export var sent_style: StyleBoxFlat
@export var missed_style: StyleBoxFlat

@onready var pad_layout: BoxContainer = %Pads
@onready var pads: Array[Button] = [%PadLeft, %PadCenter, %PadRight]
@onready var deadline: Timer = %Deadline
@onready var time_bar: ProgressBar = %TimeBar
@onready var time_label: Label = %Time
@onready var primary: Button = %Primary
@onready var restart: Button = %Restart
@onready var overlay: Control = %Overlay
@onready var overlay_title: Label = %OverlayTitle
@onready var overlay_message: Label = %OverlayMessage
@onready var indicator: ColorRect = %Indicator
@onready var progress: Label = %Progress
@onready var feedback: Label = %Feedback

var score := 0
var last_pad := -1
var missed_pad := -1
var playing := false


func _ready() -> void:
	for index in range(pads.size()):
		pads[index].pressed.connect(_submit.bind(index))
	primary.pressed.connect(_begin)
	restart.pressed.connect(_begin)
	deadline.timeout.connect(_finish.bind(false, "Time is up."))
	resized.connect(_arrange_pads)
	_arrange_pads()
	time_bar.max_value = deadline.wait_time
	_show_time(deadline.wait_time)
	_update_pads()
	primary.grab_focus()


func _arrange_pads() -> void:
	pad_layout.vertical = size.y > size.x


func _process(_delta: float) -> void:
	if playing:
		_show_time(deadline.time_left)


func _show_time(seconds: float) -> void:
	time_bar.value = seconds
	time_label.text = "%d s" % ceili(seconds)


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
	last_pad = -1
	missed_pad = -1
	playing = true
	deadline.start()
	_show_time(deadline.time_left)
	indicator.color = PLAY_COLOR
	feedback.text = "Match the lit pad."
	feedback.show()
	overlay.hide()
	restart.show()
	_update_pads()
	restart.grab_focus()


func _submit(index: int) -> void:
	if not playing:
		return
	if index != ROUTE[score]:
		missed_pad = index
		_finish(false, "Pad %d had no signal." % (index + 1))
		return
	score += 1
	last_pad = index
	if score == ROUTE.size():
		_finish(true, "All five signals relayed.")
		return
	feedback.text = "Pad %d relayed." % (index + 1)
	_update_pads()


func _finish(won: bool, message: String) -> void:
	playing = false
	_show_time(deadline.time_left)
	deadline.stop()
	indicator.color = WIN_COLOR if won else LOSE_COLOR
	overlay_title.text = "Relay complete" if won else "Relay interrupted"
	overlay_message.text = message
	primary.text = "Play again" if won else "Try again"
	feedback.hide()
	_update_pads()
	restart.hide()
	overlay.show()
	primary.grab_focus()


func _update_pads() -> void:
	progress.text = "%d / %d signals" % [score, ROUTE.size()]
	for index in range(pads.size()):
		var pad := pads[index]
		var lit: bool = playing and index == ROUTE[score]
		var pad_style: StyleBoxFlat
		pad.disabled = not playing
		pad.text = str(index + 1)
		if lit:
			pad.text += "\nLIT"
			pad_style = signal_style
		elif index == missed_pad:
			pad.text += "\nMISSED"
			pad_style = missed_style
		elif index == last_pad and missed_pad == -1:
			pad.text += "\nSENT"
			pad_style = sent_style
		for style in PAD_STYLES:
			if pad_style:
				pad.add_theme_stylebox_override(style, pad_style)
			else:
				pad.remove_theme_stylebox_override(style)
		for color in PAD_COLORS:
			if lit:
				pad.add_theme_color_override(color, SIGNAL_INK)
			else:
				pad.remove_theme_color_override(color)
		if pad_style and not lit:
			pad.add_theme_color_override(&"font_disabled_color", RECEIPT_INK)
		else:
			pad.remove_theme_color_override(&"font_disabled_color")
