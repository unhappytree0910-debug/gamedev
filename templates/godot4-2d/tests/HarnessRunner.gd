extends Node

class RuntimeLogger extends Logger:
	var errors: Array[String] = []
	var warnings: Array[String] = []
	var mutex := Mutex.new()

	func _log_error(function: String, file: String, line: int, code: String,
			rationale: String, _editor_notify: bool, error_type: int,
			_script_backtraces: Array[ScriptBacktrace]) -> void:
		var message := "%s (%s:%d in %s)" % [rationale if not rationale.is_empty() else code,
			file, line, function]
		mutex.lock()
		if error_type == Logger.ERROR_TYPE_WARNING:
			warnings.append(message)
		else:
			errors.append(message)
		mutex.unlock()


var _out_dir: String
var _scenario_name: String
var _total_frames := 0
var _min_fps := INF
var _logger := RuntimeLogger.new()
var _errors: Array[String] = []
var _frames_meta: Array[Dictionary] = []
var _assertion_results: Array[Dictionary] = []
var _actions: Dictionary = {}
var _captures: Dictionary = {}
var _active_inputs: Dictionary = {}


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := {}
	for argument in OS.get_cmdline_user_args():
		var parts := argument.split("=", true, 1)
		if parts.size() == 2:
			args[parts[0]] = parts[1]

	var scenario_path: String = args.get("--harness-scenario", "")
	_out_dir = args.get("--harness-out", "")
	if scenario_path.is_empty() or _out_dir.is_empty():
		printerr("Pass -- --harness-scenario=<path> --harness-out=<directory>.")
		get_tree().quit(1)
		return
	_out_dir = ProjectSettings.globalize_path(_out_dir)
	if DirAccess.make_dir_recursive_absolute(_out_dir) != OK:
		printerr("Could not create harness output directory: ", _out_dir)
		get_tree().quit(1)
		return

	OS.add_logger(_logger)
	var scenario := _load_scenario(scenario_path)
	if not _errors.is_empty():
		_finish()
		return

	var scene: String = args.get("--harness-scene", ProjectSettings.get_setting("application/run/main_scene"))
	if get_tree().change_scene_to_file(scene) != OK:
		_errors.append("Could not load scene: " + scene)
		_finish()
		return
	await get_tree().scene_changed

	var max_frames := int(scenario.get("max_frames", 180))
	for offset in max_frames:
		var frame := offset + 1
		await get_tree().process_frame
		_total_frames = frame
		var delta := get_process_delta_time()
		var fps := snappedf(1.0 / delta, 0.01) if delta > 0.0 else 0.0
		_min_fps = minf(_min_fps, fps)
		for action: Dictionary in _actions.get(frame, []):
			_inject(action)
		if _captures.has(frame) or frame == max_frames:
			# Headless runs without captures have no framebuffer to wait for.
			if DisplayServer.get_name() != "headless":
				await RenderingServer.frame_post_draw
			for capture: Dictionary in _captures.get(frame, []):
				_capture(frame, capture.label, fps)

	for condition: Dictionary in scenario.get("assertions", []):
		_assertion_results.append(_evaluate(condition))
	_finish()


func _load_scenario(path: String) -> Dictionary:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		_errors.append("Could not read scenario: " + path)
		return {}
	var json := JSON.new()
	if json.parse(file.get_as_text()) != OK:
		_errors.append("Invalid scenario JSON at line %d: %s" % [json.get_error_line(),
			json.get_error_message()])
		return {}

	var data: Variant = json.data
	if not data is Dictionary or not _nonempty_string(data.get("name")):
		_errors.append("Scenario must be an object with a nonempty name.")
		return {}
	_scenario_name = data.name
	var max_frames: Variant = data.get("max_frames", 180)
	if not _valid_frame(max_frames, INF):
		_errors.append("max_frames must be a positive integer.")
		return {}
	for key in ["actions", "captures", "assertions"]:
		if not data.get(key, []) is Array:
			_errors.append("%s must be an array." % key)
			return {}
	if data.get("captures", []).size() > 9:
		_errors.append("A scenario can have at most nine captures.")
		return {}
	if not data.get("captures", []).is_empty() and DisplayServer.get_name() == "headless":
		_errors.append("Captures require a rendering display. Run with xvfb-run and OpenGL.")
		return {}

	for action: Variant in data.get("actions", []):
		if not action is Dictionary or not _valid_frame(action.get("frame"), max_frames) \
				or not _nonempty_string(action.get("action")) or not action.get("pressed") is bool:
			_errors.append("Each action needs a valid frame, action name and boolean pressed value.")
			return {}
		if not InputMap.has_action(action.action):
			_errors.append("Unknown Input Map action: " + action.action)
			return {}
		_actions.get_or_add(int(action.frame), []).append(action)
	for capture: Variant in data.get("captures", []):
		if not capture is Dictionary or not _valid_frame(capture.get("frame"), max_frames) \
				or not _nonempty_string(capture.get("label")):
			_errors.append("Each capture needs a valid frame and label.")
			return {}
		_captures.get_or_add(int(capture.frame), []).append(capture)
	for condition: Variant in data.get("assertions", []):
		if not condition is Dictionary or not _nonempty_string(condition.get("name")) \
				or not _nonempty_string(condition.get("node")):
			_errors.append("Each assertion needs a name and node path.")
			return {}
		match condition.get("type"):
			"node_exists":
				pass
			"property":
				if not _nonempty_string(condition.get("property")) or not condition.has("value") \
						or not condition.get("op", "eq") in ["eq", "ne", "lt", "lte", "gt", "gte"]:
					_errors.append("Property assertions need a property, value and supported op.")
					return {}
			_:
				_errors.append("Assertion type must be node_exists or property.")
				return {}
	return data


func _valid_frame(value: Variant, upper_bound: float) -> bool:
	return (value is int or value is float) and is_finite(value) \
		and value >= 1 and value <= upper_bound and floor(value) == value


func _nonempty_string(value: Variant) -> bool:
	return value is String and not value.strip_edges().is_empty()


func _inject(action: Dictionary) -> void:
	var event := InputEventAction.new()
	event.action = action.action
	event.pressed = action.pressed
	event.strength = 1.0 if event.pressed else 0.0
	Input.parse_input_event(event)
	Input.flush_buffered_events()
	if event.pressed:
		_active_inputs[event.action] = true
	else:
		_active_inputs.erase(event.action)


func _capture(frame: int, label: String, fps: float) -> void:
	var index := _frames_meta.size()
	var filename := "frame_%02d.png" % index
	var image := get_viewport().get_texture().get_image()
	if image == null or image.is_empty() or image.save_png(_out_dir.path_join(filename)) != OK:
		_errors.append("Could not save capture at frame %d: %s" % [frame, label])
		return
	var inputs := _active_inputs.keys()
	inputs.sort()
	_frames_meta.append({"index": index, "frame": frame, "label": label,
		"active_inputs": inputs, "fps": fps, "file": filename})


func _evaluate(condition: Dictionary) -> Dictionary:
	var path := NodePath(condition.node)
	var scene := get_tree().current_scene
	var node := scene.get_node_or_null(path) if scene != null else null
	var result := {"name": condition.name, "passed": false, "detail": "Missing node: " + condition.node}
	if node == null:
		return result
	if condition.type == "node_exists":
		result.passed = true
		result.detail = "Found node: " + condition.node
		return result

	var property := NodePath(":" + condition.property.trim_prefix(":"))
	if property.get_subname_count() == 0 or not property.get_subname(0) in node:
		result.detail = "Unknown property: %s on %s" % [condition.property, condition.node]
		return result

	var actual: Variant = node.get_indexed(property)
	var expected: Variant = condition.value
	var op: String = condition.get("op", "eq")
	result.passed = _compare(actual, expected, op)
	result.detail = "%s property %s was %s (expected %s %s)" % [condition.node, condition.property,
		str(actual), op, str(expected)]
	return result


func _compare(actual: Variant, expected: Variant, op: String) -> bool:
	var numeric := (actual is int or actual is float) and (expected is int or expected is float)
	var equal: bool = (numeric or typeof(actual) == typeof(expected)) and actual == expected
	match op:
		"eq":
			return equal
		"ne":
			return not equal
		"lt":
			return numeric and actual < expected
		"lte":
			return numeric and actual <= expected
		"gt":
			return numeric and actual > expected
		"gte":
			return numeric and actual >= expected
	return false


func _finish() -> void:
	_write_json("frames_meta.json", _frames_meta)
	OS.remove_logger(_logger)
	_errors.append_array(_logger.errors)
	var orphans := int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	var written := _write_json("telemetry.json", {
		"engine": "godot4", "scenario": _scenario_name, "total_frames": _total_frames,
		"errors": _errors, "warnings": _logger.warnings, "orphan_nodes": orphans,
		"min_fps": _min_fps if is_finite(_min_fps) else 0.0, "assertions": _assertion_results,
	})
	var passed := written and _errors.is_empty() and orphans == 0
	for result in _assertion_results:
		passed = passed and result.passed
	get_tree().quit(0 if passed else 1)


func _write_json(filename: String, data: Variant) -> bool:
	var path := _out_dir.path_join(filename)
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file != null and file.store_string(JSON.stringify(data, "\t") + "\n"):
		return true
	var message := "Could not write " + path
	printerr(message)
	_errors.append(message)
	return false
