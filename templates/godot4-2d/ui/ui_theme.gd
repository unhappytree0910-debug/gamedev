class_name UiTheme
extends RefCounted

const DISPLAY_FONT := preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
const BODY_FONT := preload("res://assets/fonts/Manrope-Medium.ttf")
const BOLD_FONT := preload("res://assets/fonts/Manrope-Bold.ttf")
const MONO_FONT := preload("res://assets/fonts/IBMPlexMono-Medium.ttf")
const KOREAN_FONT := preload("res://assets/fonts/NotoSansKR.ttf")

static var _data: Dictionary
static var _fonts: Dictionary


static func _tokens() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string("res://ui/design_tokens.json"))
	return _data


static func color(role: String) -> Color:
	return Color(_tokens().colors[role])


static func metric(group: String, key: String) -> int:
	return int(_tokens()[group][key])


static func duration(key: String, reduced: bool) -> float:
	return 0.0 if reduced else metric("motion", key) / 1000.0


static func font(face: String) -> Font:
	if _fonts.is_empty():
		_fonts = {"display": DISPLAY_FONT, "body": BODY_FONT, "bold": BOLD_FONT, "mono": MONO_FONT}
		for variant in _fonts.values():
			variant.fallbacks = [KOREAN_FONT]
	return _fonts[face]


static func box(fill: Color, border: Color = Color.TRANSPARENT, width: int = 0) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = fill
	style.border_color = border
	style.set_border_width_all(width)
	style.set_corner_radius_all(metric("layout", "radius"))
	return style


static func text(value: String, size: int, tone: String = "text", face: String = "body") -> Label:
	var control := Label.new()
	control.text = value
	control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	control.add_theme_font_override("font", font(face))
	control.add_theme_font_size_override("font_size", size)
	control.add_theme_color_override("font_color", color(tone))
	return control


static func rule() -> ColorRect:
	var line := ColorRect.new()
	line.color = color("edge")
	line.custom_minimum_size.y = 1
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return line


static func margins(horizontal: int, vertical: int) -> MarginContainer:
	var container := MarginContainer.new()
	container.mouse_filter = Control.MOUSE_FILTER_IGNORE
	container.add_theme_constant_override("margin_left", horizontal)
	container.add_theme_constant_override("margin_right", horizontal)
	container.add_theme_constant_override("margin_top", vertical)
	container.add_theme_constant_override("margin_bottom", vertical)
	return container
