class_name RoutePreview
extends Control

signal briefing_requested

var open_button: GameButton
var title: Label
var objective: Label

var _current_art: TextureRect
var _outgoing_art: TextureRect
var _contrast: ShaderMaterial
var _art_transition: Tween
var _top_inset: MarginContainer
var _bottom_inset: MarginContainer
var _sector: Label
var _coordinates: PanelContainer
var _coordinate_value: Label
var _footer: BoxContainer
var _exposure_caption: Label
var _exposure: Label
var _time_caption: Label
var _time: Label


func _ready() -> void:
	clip_contents = true
	_outgoing_art = _add_art_layer()
	_current_art = _add_art_layer()
	var contrast := ColorRect.new()
	_contrast = ShaderMaterial.new()
	_contrast.shader = preload("res://ui/art_contrast.gdshader")
	contrast.material = _contrast
	contrast.mouse_filter = MOUSE_FILTER_IGNORE
	contrast.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(contrast)
	var outline := Panel.new()
	outline.mouse_filter = MOUSE_FILTER_IGNORE
	outline.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	outline.add_theme_stylebox_override("panel", UiTheme.box(Color.TRANSPARENT, UiTheme.color("edge"), 1))
	add_child(outline)
	_build_locator()
	_build_decision_area()


func _add_art_layer() -> TextureRect:
	var landscape := TextureRect.new()
	landscape.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	landscape.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	landscape.mouse_filter = MOUSE_FILTER_IGNORE
	landscape.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(landscape)
	return landscape


func _build_locator() -> void:
	_top_inset = UiTheme.margins(34, 30)
	_top_inset.set_anchors_and_offsets_preset(PRESET_TOP_WIDE)
	add_child(_top_inset)
	var locator := HBoxContainer.new()
	locator.mouse_filter = MOUSE_FILTER_IGNORE
	_top_inset.add_child(locator)
	_sector = UiTheme.text("", UiTheme.metric("type", "meta"), "text", "mono")
	locator.add_child(_tag(_sector))
	var gap := Control.new()
	gap.mouse_filter = MOUSE_FILTER_IGNORE
	gap.size_flags_horizontal = SIZE_EXPAND_FILL
	locator.add_child(gap)
	_coordinate_value = UiTheme.text("", UiTheme.metric("type", "meta"), "muted", "mono")
	_coordinates = _tag(_coordinate_value)
	locator.add_child(_coordinates)


func _tag(caption: Label) -> PanelContainer:
	var panel := PanelContainer.new()
	panel.mouse_filter = MOUSE_FILTER_IGNORE
	panel.add_theme_stylebox_override("panel", UiTheme.box(UiTheme.color("ink"), UiTheme.color("edge"), 1))
	var inset := UiTheme.margins(11, 7)
	panel.add_child(inset)
	inset.add_child(caption)
	return panel


func _build_decision_area() -> void:
	_bottom_inset = UiTheme.margins(34, 34)
	_bottom_inset.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_bottom_inset)
	var content := VBoxContainer.new()
	content.mouse_filter = MOUSE_FILTER_IGNORE
	content.alignment = BoxContainer.ALIGNMENT_END
	content.add_theme_constant_override("separation", 12)
	_bottom_inset.add_child(content)
	var heading := VBoxContainer.new()
	heading.mouse_filter = MOUSE_FILTER_IGNORE
	heading.add_theme_constant_override("separation", -9)
	content.add_child(heading)
	title = UiTheme.text("", UiTheme.metric("type", "hero_title"), "text", "display")
	title.name = "HeroTitle"
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	heading.add_child(title)
	objective = UiTheme.text("", 16, "muted")
	objective.name = "RouteObjective"
	objective.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	heading.add_child(objective)
	var gap := Control.new()
	gap.mouse_filter = MOUSE_FILTER_IGNORE
	gap.custom_minimum_size.y = 6
	content.add_child(gap)
	content.add_child(UiTheme.rule())
	_footer = BoxContainer.new()
	_footer.mouse_filter = MOUSE_FILTER_IGNORE
	_footer.add_theme_constant_override("separation", 12)
	content.add_child(_footer)
	var facts := HBoxContainer.new()
	facts.mouse_filter = MOUSE_FILTER_IGNORE
	facts.size_flags_horizontal = SIZE_EXPAND_FILL
	facts.add_theme_constant_override("separation", 52)
	_footer.add_child(facts)
	_exposure_caption = UiTheme.text("", UiTheme.metric("type", "meta"), "muted", "mono")
	_exposure = UiTheme.text("", 18, "accent", "bold")
	_time_caption = UiTheme.text("", UiTheme.metric("type", "meta"), "muted", "mono")
	_time = UiTheme.text("", 18, "text", "bold")
	facts.add_child(_stat(_exposure_caption, _exposure))
	facts.add_child(_stat(_time_caption, _time))
	open_button = GameButton.new()
	open_button.name = "OpenBriefing"
	open_button.apply_kind("primary")
	open_button.custom_minimum_size = Vector2(205, 52)
	open_button.pressed.connect(func() -> void: briefing_requested.emit())
	_footer.add_child(open_button)


func _stat(caption: Label, value: Label) -> VBoxContainer:
	var stat := VBoxContainer.new()
	stat.mouse_filter = MOUSE_FILTER_IGNORE
	stat.add_theme_constant_override("separation", 2)
	stat.add_child(caption)
	stat.add_child(value)
	return stat


func set_compact(compact: bool, available_width: float) -> void:
	_contrast.set_shader_parameter("compact_view", compact)
	var inset := 18 if compact else UiTheme.metric("layout", "hero_inset")
	for margins in [_top_inset, _bottom_inset]:
		margins.add_theme_constant_override("margin_left", inset)
		margins.add_theme_constant_override("margin_right", inset)
	_top_inset.add_theme_constant_override("margin_top", 18 if compact else 30)
	_bottom_inset.add_theme_constant_override("margin_bottom", 18 if compact else inset)
	_coordinates.visible = available_width >= 518
	_footer.vertical = compact
	open_button.size_flags_horizontal = SIZE_EXPAND_FILL if compact else SIZE_SHRINK_END
	var title_size := UiTheme.metric("type", "hero_title")
	if compact:
		title_size = clampi(int(available_width * 0.14), 40, UiTheme.metric("type", "compact_title"))
	elif available_width < 720:
		title_size = clampi(int(available_width * 0.126), 54, title_size)
	title.add_theme_font_size_override("font_size", title_size)
	objective.add_theme_font_size_override("font_size", 15 if compact else 16)


func show_route(route: Dictionary, locale: String, reduced: bool) -> void:
	_sector.text = ExpeditionCatalog.label("sector", locale) % route.sector
	_coordinate_value.text = route.coords
	title.text = ExpeditionCatalog.route_text(route, "name", locale).to_upper()
	objective.text = ExpeditionCatalog.route_text(route, "objective", locale)
	_exposure_caption.text = ExpeditionCatalog.label("exposure", locale)
	_exposure.text = ExpeditionCatalog.label(route.exposure, locale)
	var risk_role: String = {"low": "good", "moderate": "accent", "high": "high"}[route.exposure]
	_exposure.add_theme_color_override("font_color", UiTheme.color(risk_role))
	_time_caption.text = ExpeditionCatalog.label("eta", locale)
	_time.text = ExpeditionCatalog.label("minutes", locale) % route.minutes
	open_button.text = "%s    →" % ExpeditionCatalog.label("open", locale)
	_swap_art(route.image, reduced)


func _swap_art(texture: Texture2D, reduced: bool) -> void:
	if _current_art.texture == texture and not reduced:
		return
	if _art_transition != null and _art_transition.is_valid():
		_art_transition.kill()
	_outgoing_art.texture = _current_art.texture
	_current_art.texture = texture
	if _outgoing_art.texture == null or reduced:
		_current_art.modulate.a = 1.0
		_outgoing_art.texture = null
		return
	_current_art.modulate.a = 0.0
	_art_transition = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_art_transition.tween_property(_current_art, "modulate:a", 1.0, UiTheme.duration("selection_ms", reduced))
	_art_transition.tween_callback(func() -> void: _outgoing_art.texture = null)
