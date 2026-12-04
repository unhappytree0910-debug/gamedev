class_name GameButton
extends Button


func apply_kind(kind: String = "secondary", horizontal_padding: int = 16) -> void:
	var primary := kind == "primary"
	var tab := kind == "tab"
	var selected := kind == "active_tab"
	var foreground := UiTheme.color("accent_ink" if primary else "text")
	var normal := UiTheme.color("surface")
	if primary:
		normal = UiTheme.color("accent")
	elif tab or selected:
		normal = Color.TRANSPARENT
	var edge := Color.TRANSPARENT if primary or tab or selected else UiTheme.color("edge")
	var normal_box := _button_box(normal, edge, horizontal_padding)
	var hover_box := _button_box(UiTheme.color("accent_hover" if primary else "panel"), edge, horizontal_padding)
	var pressed_box := _button_box(UiTheme.color("accent_press" if primary else "selected"), edge, horizontal_padding)
	if selected:
		for style in [normal_box, hover_box, pressed_box]:
			style.border_color = UiTheme.color("accent")
			style.set_border_width_all(0)
			style.border_width_bottom = 2
			style.set_corner_radius_all(0)
	var focus := UiTheme.box(Color.TRANSPARENT, UiTheme.color("focus"), 2)
	var disabled_box := _button_box(UiTheme.color("panel"), UiTheme.color("edge"), horizontal_padding)
	add_theme_stylebox_override("normal", normal_box)
	add_theme_stylebox_override("hover", hover_box)
	add_theme_stylebox_override("pressed", pressed_box)
	add_theme_stylebox_override("focus", focus)
	add_theme_stylebox_override("disabled", disabled_box)
	for role in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
		add_theme_color_override(role, foreground if kind != "tab" else UiTheme.color("muted"))
	add_theme_color_override("font_disabled_color", UiTheme.color("quiet"))
	add_theme_font_override("font", UiTheme.font("bold"))
	add_theme_font_size_override("font_size", UiTheme.metric("type", "button"))
	custom_minimum_size.y = UiTheme.metric("layout", "tap")
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND


func _button_box(fill: Color, border: Color, horizontal_padding: int) -> StyleBoxFlat:
	var style := UiTheme.box(fill, border, 1)
	style.content_margin_left = horizontal_padding
	style.content_margin_right = horizontal_padding
	style.content_margin_top = 7
	style.content_margin_bottom = 7
	return style
