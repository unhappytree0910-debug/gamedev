class_name BriefingDialog
extends Control

signal dismissed
signal confirmed

var panel: PanelContainer
var close_button: GameButton
var confirm_button: GameButton
var readiness: ProgressBar

var _eyebrow: Label
var _title: Label
var _description: Label
var _readiness_label: Label
var _readiness_value: Label
var _animation: Tween


func _ready() -> void:
	var shade := ColorRect.new()
	shade.color = UiTheme.color("overlay")
	shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	shade.gui_input.connect(_on_shade_input)
	add_child(shade)
	var center := CenterContainer.new()
	center.mouse_filter = MOUSE_FILTER_IGNORE
	center.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(center)
	panel = PanelContainer.new()
	panel.name = "BriefingPanel"
	panel.add_theme_stylebox_override("panel", UiTheme.box(UiTheme.color("panel"), UiTheme.color("edge"), 1))
	center.add_child(panel)

	var inset := UiTheme.margins(28, 28)
	panel.add_child(inset)
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 13)
	inset.add_child(content)
	_eyebrow = UiTheme.text("", 12, "accent", "mono")
	content.add_child(_eyebrow)
	_title = UiTheme.text("", UiTheme.metric("type", "dialog_title"), "text", "display")
	_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	content.add_child(_title)
	_description = UiTheme.text("", 16, "muted")
	_description.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	content.add_child(_description)
	content.add_child(UiTheme.rule())

	var meter_caption := HBoxContainer.new()
	content.add_child(meter_caption)
	_readiness_label = UiTheme.text("", 12, "muted", "mono")
	_readiness_label.size_flags_horizontal = SIZE_EXPAND_FILL
	meter_caption.add_child(_readiness_label)
	_readiness_value = UiTheme.text("", 14, "accent", "mono")
	meter_caption.add_child(_readiness_value)
	readiness = ProgressBar.new()
	readiness.name = "Readiness"
	readiness.custom_minimum_size.y = 9
	readiness.show_percentage = false
	readiness.add_theme_stylebox_override("background", UiTheme.box(UiTheme.color("surface")))
	readiness.add_theme_stylebox_override("fill", UiTheme.box(UiTheme.color("accent")))
	content.add_child(readiness)

	var actions := HBoxContainer.new()
	actions.alignment = BoxContainer.ALIGNMENT_END
	actions.add_theme_constant_override("separation", 10)
	content.add_child(actions)
	close_button = GameButton.new()
	close_button.name = "CloseBriefing"
	close_button.apply_kind()
	close_button.pressed.connect(func() -> void: dismissed.emit())
	actions.add_child(close_button)
	confirm_button = GameButton.new()
	confirm_button.name = "QueueExpedition"
	confirm_button.apply_kind("primary")
	confirm_button.pressed.connect(func() -> void: confirmed.emit())
	actions.add_child(confirm_button)
	resized.connect(_size_panel)
	hide()


func present(route: Dictionary, locale: String, queued: bool, reduced: bool) -> void:
	_stop_animation()
	_eyebrow.text = "%s / %s" % [ExpeditionCatalog.label("briefing", locale), route.sector]
	_title.text = ExpeditionCatalog.route_text(route, "name", locale).to_upper()
	_description.text = ExpeditionCatalog.route_text(route, "brief", locale)
	_readiness_label.text = ExpeditionCatalog.label("readiness", locale)
	_readiness_value.text = "%d%%" % route.readiness
	readiness.accessibility_name = _readiness_label.text
	close_button.text = ExpeditionCatalog.label("close", locale)
	confirm_button.text = ExpeditionCatalog.label("already_queued" if queued else "queue", locale)
	confirm_button.disabled = queued
	_size_panel()
	show()
	close_button.grab_focus()
	if reduced:
		panel.modulate.a = 1.0
		readiness.value = route.readiness
		return
	panel.modulate.a = 0.0
	readiness.value = 0.0
	_animation = create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_animation.tween_property(panel, "modulate:a", 1.0, UiTheme.duration("dialog_ms", reduced))
	_animation.tween_property(readiness, "value", float(route.readiness), UiTheme.duration("readiness_ms", reduced))


func close() -> void:
	_stop_animation()
	hide()


func _size_panel() -> void:
	if not is_instance_valid(panel):
		return
	var compact := size.x < 650
	panel.custom_minimum_size.x = minf(UiTheme.metric("layout", "modal_width"), size.x - 32)
	_title.add_theme_font_size_override("font_size", 36 if compact else UiTheme.metric("type", "dialog_title"))


func _stop_animation() -> void:
	if _animation != null and _animation.is_valid():
		_animation.kill()


func _input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		dismissed.emit()
	elif event is InputEventKey and event.pressed and event.keycode == KEY_TAB:
		get_viewport().set_input_as_handled()
		if close_button.has_focus() and not confirm_button.disabled:
			confirm_button.grab_focus()
		else:
			close_button.grab_focus()


func _on_shade_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		dismissed.emit()
