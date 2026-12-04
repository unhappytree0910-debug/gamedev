extends Node

@onready var directory: ExpeditionDirectory = $Directory
var failures: PackedStringArray = []
var checks := 0


func _ready() -> void:
	if "--verify-ui" in OS.get_cmdline_user_args():
		_run_in_test_viewport.call_deferred()


func _run_in_test_viewport() -> void:
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1440, 900)
	viewport.disable_3d = true
	add_child(viewport)
	directory.reparent(viewport, false)
	await get_tree().process_frame
	await _verify()


func _verify() -> void:
	await get_tree().process_frame
	var preview: RoutePreview = _find("RoutePreview")
	var dialog: BriefingDialog = _find("Briefing")
	var shelf: RouteButton = _find("Route1")
	var motion: GameButton = _find("Motion")
	var log_tab: GameButton = _find("LogTab")
	_check(preview.title.text == "CINDER BASIN", "Initial title binds to the first route")
	await _click(log_tab)
	_check(directory.showing_log and directory.queued_routes.is_empty(), "Flight log has a usable empty state")
	await _key(KEY_ESCAPE)
	_check(not directory.showing_log, "Escape returns from the flight log")
	await _click(shelf)
	_check(directory.selected_index == 1 and shelf.button_pressed, "Pointer selection updates route and selection state")
	_check(preview.title.text == "GLASSWATER SHELF", "Selection also updates the preview title")
	await _key(KEY_DOWN)
	_check(directory.selected_index == 2, "Arrow keys change the selected route")
	await _key(KEY_ENTER)
	_check(dialog.visible and dialog.close_button.has_focus(), "Enter opens the briefing and sets modal focus")
	_check(dialog.readiness.value < 54, "Equipment readiness enters at an intermediate value")
	await _key(KEY_ESCAPE)
	_check(not dialog.visible and preview.open_button.has_focus(), "Escape interrupts entrance and restores focus")
	await _key(KEY_ENTER)
	await get_tree().create_timer(0.45).timeout
	_check(dialog.visible and is_equal_approx(dialog.readiness.value, 54.0), "Reopening completes motion with correct data")
	await _key(KEY_TAB)
	_check(dialog.confirm_button.has_focus(), "Tab advances inside the modal")
	await _key(KEY_TAB)
	_check(dialog.close_button.has_focus(), "Tab remains inside the modal")
	await _click(dialog.confirm_button)
	_check(directory.queued_routes == [2] and not dialog.visible, "Confirmation queues the selected route and closes the dialog")
	_check(_find("QueueNotice").visible, "Confirmation produces visible feedback")
	await _click(preview.open_button)
	_check(dialog.confirm_button.disabled, "Already queued routes disable duplicate confirmation")
	await _click(dialog.confirm_button)
	_check(directory.queued_routes == [2], "Clicking disabled confirmation preserves exactly one entry")
	await _click(dialog.close_button)
	await _click(log_tab)
	_check(directory.showing_log and _find("QueuedRoute2") != null, "Flight log displays the queued route")
	await _click(_find("BackToExpeditions"))
	_check(not directory.showing_log and directory.selected_index == 2, "Returning from Flight log preserves selection")
	await _click(_find("Language"))
	_check(directory.locale == "ko" and preview.title.text == "흑요석 능선", "Korean locale updates visible route text")
	_check(UiTheme.font("display").has_char("흑".unicode_at(0)), "Display font can render the Korean fallback")
	await _click(motion)
	await _click(preview.open_button)
	_check(directory.reduced_motion and is_equal_approx(dialog.readiness.value, 54.0), "Reduced motion completes readiness immediately")
	_check(dialog.panel.modulate.a == 1.0, "Reduced motion shows the dialog immediately")
	await _click(dialog.close_button)
	var viewport := directory.get_viewport() as SubViewport
	viewport.size = Vector2i(320, 667)
	for _frame in range(3):
		await get_tree().process_frame
	var right_limit := viewport.size.x - UiTheme.metric("layout", "compact_gutter")
	_check(motion.get_global_rect().end.x <= right_limit, "Korean settings fit the narrow safe margin")
	_check(preview.get_global_rect().end.x <= right_limit, "Narrow layout keeps the full preview in bounds")
	await _click(_find("Language"))
	_check(directory.locale == "en" and motion.get_global_rect().end.x <= right_limit, "English settings fit after changing locale at narrow width")
	print("Afterlight native UI: %s (%d checks, %d failures)" % ["PASS" if failures.is_empty() else "FAIL", checks, failures.size()])
	for failure in failures:
		push_error(failure)
	get_tree().quit(0 if failures.is_empty() else 1)


func _find(node_name: String) -> Node:
	return directory.find_child(node_name, true, false)


func _check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures.append(description)


func _click(control: Control) -> void:
	if control == null:
		_check(false, "Expected input target exists")
		return
	var point := control.get_global_rect().get_center()
	var motion := InputEventMouseMotion.new()
	motion.position = point
	motion.global_position = point
	directory.get_viewport().push_input(motion, true)
	for pressed in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = point
		event.global_position = point
		event.pressed = pressed
		event.button_mask = MOUSE_BUTTON_MASK_LEFT if pressed else 0
		directory.get_viewport().push_input(event, true)
		await get_tree().process_frame


func _key(code: Key) -> void:
	for pressed in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.pressed = pressed
		directory.get_viewport().push_input(event, true)
		await get_tree().process_frame
