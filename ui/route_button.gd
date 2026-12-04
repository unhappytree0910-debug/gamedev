class_name RouteButton
extends Button

var _art: TextureRect
var _title: Label
var _detail: Label
var _marker: Label
var _stripe: ColorRect
var _inset: MarginContainer


func _ready() -> void:
	toggle_mode = true
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var surface := UiTheme.box(UiTheme.color("panel"), UiTheme.color("edge"), 1)
	var selected := UiTheme.box(UiTheme.color("selected"), UiTheme.color("selected_edge"), 1)
	add_theme_stylebox_override("normal", surface)
	add_theme_stylebox_override("hover", UiTheme.box(UiTheme.color("surface"), UiTheme.color("quiet"), 1))
	add_theme_stylebox_override("pressed", selected)
	add_theme_stylebox_override("hover_pressed", selected)
	add_theme_stylebox_override("focus", UiTheme.box(Color.TRANSPARENT, UiTheme.color("focus"), 2))

	_inset = UiTheme.margins(11, 8)
	_inset.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_inset)
	var line := HBoxContainer.new()
	line.mouse_filter = MOUSE_FILTER_IGNORE
	line.add_theme_constant_override("separation", 14)
	_inset.add_child(line)
	_art = TextureRect.new()
	_art.custom_minimum_size = Vector2(66, 58)
	_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_art.mouse_filter = MOUSE_FILTER_IGNORE
	line.add_child(_art)

	var labels := VBoxContainer.new()
	labels.alignment = BoxContainer.ALIGNMENT_CENTER
	labels.size_flags_horizontal = SIZE_EXPAND_FILL
	labels.mouse_filter = MOUSE_FILTER_IGNORE
	labels.add_theme_constant_override("separation", 4)
	line.add_child(labels)
	_title = UiTheme.text("", UiTheme.metric("type", "route_title"), "text", "bold")
	_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	labels.add_child(_title)
	_detail = UiTheme.text("", UiTheme.metric("type", "meta"), "muted", "mono")
	_detail.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	labels.add_child(_detail)
	_marker = UiTheme.text("›", 22, "quiet", "display")
	_marker.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	line.add_child(_marker)
	_stripe = ColorRect.new()
	_stripe.color = UiTheme.color("accent")
	_stripe.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_stripe)


func bind_route(route: Dictionary, locale: String, selected: bool, queued: bool, compact: bool) -> void:
	var route_name := ExpeditionCatalog.route_text(route, "name", locale)
	var risk := ExpeditionCatalog.label(route.exposure, locale)
	var estimate := ExpeditionCatalog.label("minutes", locale) % route.minutes
	accessibility_name = route_name
	accessibility_description = "%s, %s" % [risk, estimate]
	set_pressed_no_signal(selected)
	_art.texture = route.image
	_art.visible = not compact
	_marker.visible = not compact
	_marker.add_theme_color_override("font_color", UiTheme.color("accent" if selected else "quiet"))
	_title.text = route_name
	_title.add_theme_font_size_override("font_size", 13 if compact else UiTheme.metric("type", "route_title"))
	_detail.add_theme_font_size_override("font_size", 11 if compact else UiTheme.metric("type", "meta"))
	var meta := "%s  /  %s" % [risk, estimate]
	if compact:
		meta = "%s %s" % [ExpeditionCatalog.label("short_" + route.exposure, locale), ExpeditionCatalog.label("short_minutes", locale) % route.minutes]
	_detail.text = (ExpeditionCatalog.label("queued", locale) if queued else meta).to_upper()
	_inset.add_theme_constant_override("margin_left", 8 if compact else 11)
	_inset.add_theme_constant_override("margin_right", 8 if compact else 11)
	custom_minimum_size = Vector2(0, 76 if compact else UiTheme.metric("layout", "route_height"))
	_stripe.visible = selected
	if compact:
		_stripe.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE)
		_stripe.offset_left = 8
		_stripe.offset_right = -8
		_stripe.offset_top = -3
		_stripe.offset_bottom = 0
	else:
		_stripe.set_anchors_and_offsets_preset(PRESET_LEFT_WIDE)
		_stripe.offset_left = 0
		_stripe.offset_right = 3
		_stripe.offset_top = 8
		_stripe.offset_bottom = -8
