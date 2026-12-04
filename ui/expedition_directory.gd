class_name ExpeditionDirectory
extends Control

var selected_index := 0
var queued_routes: Array[int] = []
var locale := "en"
var reduced_motion := false
var showing_log := false

var _compact := false
var _header: VBoxContainer
var _header_inset: MarginContainer
var _compact_nav_inset: MarginContainer
var _topbar: HBoxContainer
var _nav: HBoxContainer
var _brand: Label
var _expeditions_tab: GameButton
var _log_tab: GameButton
var _language: GameButton
var _motion: GameButton
var _page_inset: MarginContainer
var _body: VBoxContainer
var _directory: ScrollContainer
var _columns: BoxContainer
var _rail: VBoxContainer
var _rail_title: Label
var _intro: Label
var _rail_gap: Control
var _routes_label: Label
var _route_list: BoxContainer
var _route_buttons: Array[RouteButton] = []
var _preview: RoutePreview
var _log: ScrollContainer
var _log_content: VBoxContainer
var _footer: HBoxContainer
var _hint_switch: Label
var _hint_open: Label
var _notice: Label
var _notice_tween: Tween
var _dialog: BriefingDialog


func _ready() -> void:
	if OS.has_feature("web"):
		var preference: Variant = JavaScriptBridge.eval("matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : 0", true)
		reduced_motion = int(preference) == 1
	var background := ColorRect.new()
	background.color = UiTheme.color("ink")
	background.mouse_filter = MOUSE_FILTER_IGNORE
	background.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(background)
	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 0)
	root.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(root)
	_build_header(root)
	_page_inset = UiTheme.margins(0, 0)
	_page_inset.size_flags_vertical = SIZE_EXPAND_FILL
	root.add_child(_page_inset)
	_body = VBoxContainer.new()
	_body.add_theme_constant_override("separation", 13)
	_page_inset.add_child(_body)
	_build_directory()
	_build_log()
	_build_footer()
	_dialog = BriefingDialog.new()
	_dialog.name = "Briefing"
	_dialog.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_dialog.confirmed.connect(_queue_selected)
	_dialog.dismissed.connect(_close_briefing)
	add_child(_dialog)
	resized.connect(_relayout)
	_refresh_copy()
	_refresh_tabs()
	_relayout()


func _build_header(root: VBoxContainer) -> void:
	_header = VBoxContainer.new()
	_header.add_theme_constant_override("separation", 0)
	root.add_child(_header)
	_header_inset = UiTheme.margins(0, 0)
	_header.add_child(_header_inset)
	_topbar = HBoxContainer.new()
	_topbar.add_theme_constant_override("separation", 10)
	_header_inset.add_child(_topbar)
	_brand = UiTheme.text("AFTERLIGHT", UiTheme.metric("type", "brand"), "text", "display")
	_brand.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_topbar.add_child(_brand)
	var brand_spacing := Control.new()
	brand_spacing.custom_minimum_size.x = 34
	brand_spacing.name = "BrandSpacing"
	_topbar.add_child(brand_spacing)
	_nav = HBoxContainer.new()
	_nav.name = "PrimaryNavigation"
	_nav.add_theme_constant_override("separation", 8)
	_topbar.add_child(_nav)
	_expeditions_tab = _button("ExpeditionsTab", _nav, func() -> void: _navigate(false), "tab")
	_log_tab = _button("LogTab", _nav, func() -> void: _navigate(true), "tab")
	var gap := Control.new()
	gap.size_flags_horizontal = SIZE_EXPAND_FILL
	_topbar.add_child(gap)
	_language = _button("Language", _topbar, _toggle_locale)
	_motion = _button("Motion", _topbar, _toggle_motion)
	for button in [_language, _motion]:
		button.size_flags_vertical = SIZE_SHRINK_CENTER
	_compact_nav_inset = UiTheme.margins(0, 0)
	_header.add_child(_compact_nav_inset)
	_compact_nav_inset.hide()
	_header.add_child(UiTheme.rule())


func _build_directory() -> void:
	_directory = _scroll_panel("DirectoryScroll")
	_body.add_child(_directory)
	_columns = BoxContainer.new()
	_columns.size_flags_horizontal = SIZE_EXPAND_FILL
	_columns.size_flags_vertical = SIZE_EXPAND_FILL
	_directory.add_child(_columns)
	_rail = VBoxContainer.new()
	_rail.add_theme_constant_override("separation", 9)
	_columns.add_child(_rail)
	var rail_start := Control.new()
	rail_start.name = "RailStart"
	_rail.add_child(rail_start)
	_rail_title = UiTheme.text("", UiTheme.metric("type", "section_title"), "text", "display")
	_rail_title.name = "DirectoryTitle"
	_rail.add_child(_rail_title)
	_intro = UiTheme.text("", UiTheme.metric("type", "body"), "muted")
	_intro.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_rail.add_child(_intro)
	_rail_gap = Control.new()
	_rail.add_child(_rail_gap)
	_routes_label = UiTheme.text("", UiTheme.metric("type", "meta"), "muted", "mono")
	_rail.add_child(_routes_label)
	_route_list = BoxContainer.new()
	_route_list.name = "Routes"
	_rail.add_child(_route_list)
	for i in ExpeditionCatalog.ROUTES.size():
		var button := RouteButton.new()
		button.name = "Route%d" % i
		button.size_flags_horizontal = SIZE_EXPAND_FILL
		button.pressed.connect(_select_route.bind(i))
		_route_list.add_child(button)
		_route_buttons.append(button)
	_preview = RoutePreview.new()
	_preview.name = "RoutePreview"
	_preview.size_flags_horizontal = SIZE_EXPAND_FILL
	_preview.size_flags_vertical = SIZE_EXPAND_FILL
	_preview.briefing_requested.connect(_open_briefing)
	_columns.add_child(_preview)


func _build_log() -> void:
	_log = _scroll_panel("FlightLog")
	_body.add_child(_log)
	_log_content = VBoxContainer.new()
	_log_content.size_flags_horizontal = SIZE_EXPAND_FILL
	_log_content.add_theme_constant_override("separation", 12)
	_log.add_child(_log_content)
	_log.hide()


func _build_footer() -> void:
	_footer = HBoxContainer.new()
	_footer.add_theme_constant_override("separation", 24)
	_footer.custom_minimum_size.y = 23
	_body.add_child(_footer)
	_hint_switch = UiTheme.text("", UiTheme.metric("type", "meta"), "quiet", "mono")
	_hint_open = UiTheme.text("", UiTheme.metric("type", "meta"), "quiet", "mono")
	_footer.add_child(_hint_switch)
	_footer.add_child(_hint_open)
	_notice = UiTheme.text("", UiTheme.metric("type", "meta"), "good", "bold")
	_notice.name = "QueueNotice"
	_notice.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_notice.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_notice.size_flags_horizontal = SIZE_EXPAND_FILL
	_footer.add_child(_notice)
	_notice.hide()


func _scroll_panel(node_name: String) -> ScrollContainer:
	var scroll_panel := ScrollContainer.new()
	scroll_panel.name = node_name
	scroll_panel.size_flags_vertical = SIZE_EXPAND_FILL
	scroll_panel.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll_panel.follow_focus = true
	var thumb := UiTheme.box(UiTheme.color("quiet"))
	thumb.content_margin_left = 5
	thumb.content_margin_right = 2
	scroll_panel.get_v_scroll_bar().add_theme_stylebox_override("grabber", thumb)
	return scroll_panel


func _button(node_name: String, parent: Container, action: Callable, kind: String = "secondary") -> GameButton:
	var button := GameButton.new()
	button.name = node_name
	button.apply_kind(kind)
	button.pressed.connect(action)
	parent.add_child(button)
	return button


func _relayout() -> void:
	_compact = size.x < UiTheme.metric("layout", "compact_breakpoint")
	var split_header := size.x < 650
	var narrow_header := size.x < 360
	var gutter := UiTheme.metric("layout", "compact_gutter" if _compact else "page_gutter")
	var nav_parent: Container = _compact_nav_inset if split_header else _topbar
	if _nav.get_parent() != nav_parent:
		_nav.reparent(nav_parent, false)
		if not split_header:
			nav_parent.move_child(_nav, 2)
	_compact_nav_inset.visible = split_header
	_topbar.get_node("BrandSpacing").visible = not split_header
	_topbar.custom_minimum_size.y = 62 if split_header else UiTheme.metric("layout", "header") - 1
	var brand_size := 25 if split_header else UiTheme.metric("type", "brand")
	_brand.add_theme_font_size_override("font_size", 22 if narrow_header else brand_size)
	_topbar.add_theme_constant_override("separation", 8 if narrow_header else 10)
	for button in [_language, _motion]:
		button.apply_kind("secondary", 8 if narrow_header else 16)
	for container in [_page_inset, _header_inset, _compact_nav_inset]:
		container.add_theme_constant_override("margin_left", gutter)
		container.add_theme_constant_override("margin_right", gutter)
	_page_inset.add_theme_constant_override("margin_top", 14 if _compact else UiTheme.metric("layout", "page_top"))
	_page_inset.add_theme_constant_override("margin_bottom", 16 if _compact else UiTheme.metric("layout", "page_bottom"))
	_columns.vertical = _compact
	_columns.add_theme_constant_override("separation", 16 if _compact else UiTheme.metric("layout", "rail_gap"))
	_rail.custom_minimum_size.x = 0 if _compact else UiTheme.metric("layout", "rail")
	_rail.add_theme_constant_override("separation", 5 if _compact else 6)
	_rail.get_node("RailStart").visible = not _compact
	_rail_title.add_theme_font_size_override("font_size", 43 if _compact else UiTheme.metric("type", "section_title"))
	_rail_gap.custom_minimum_size.y = 2 if _compact else 24
	_route_list.vertical = not _compact
	_route_list.add_theme_constant_override("separation", 7 if _compact else UiTheme.metric("layout", "route_gap"))
	_preview.custom_minimum_size.y = UiTheme.metric("layout", "compact_hero") if _compact else 520
	var art_width: float = size.x - gutter * 2
	if not _compact:
		art_width -= UiTheme.metric("layout", "rail") + UiTheme.metric("layout", "rail_gap")
	_preview.set_compact(_compact, art_width)
	_update_footer()
	_refresh_routes()


func _refresh_copy() -> void:
	_expeditions_tab.text = _text("expeditions")
	_log_tab.text = _text("log")
	_language.text = _text("language")
	_language.accessibility_name = "한국어" if locale == "en" else "English"
	_motion.text = _text("motion_off" if reduced_motion else "motion_on")
	_motion.accessibility_description = _text("motion_help")
	_rail_title.text = _text("expeditions")
	_intro.text = _text("intro")
	_routes_label.text = _text("routes")
	_hint_switch.text = _text("hint_switch")
	_hint_open.text = _text("hint_open")
	_refresh_routes()
	if showing_log:
		_rebuild_log()


func _text(key: String) -> String:
	return ExpeditionCatalog.label(key, locale)


func _select_route(index: int) -> void:
	selected_index = index
	_refresh_routes()


func _refresh_routes() -> void:
	for i in _route_buttons.size():
		_route_buttons[i].bind_route(ExpeditionCatalog.ROUTES[i], locale, i == selected_index, i in queued_routes, _compact)
	_preview.show_route(ExpeditionCatalog.ROUTES[selected_index], locale, reduced_motion)


func _open_briefing() -> void:
	if not _dialog.visible and not showing_log:
		_dialog.present(ExpeditionCatalog.ROUTES[selected_index], locale, selected_index in queued_routes, reduced_motion)


func _close_briefing() -> void:
	_dialog.close()
	_preview.open_button.grab_focus()


func _queue_selected() -> void:
	if not _dialog.visible or selected_index in queued_routes:
		return
	queued_routes.append(selected_index)
	_close_briefing()
	_refresh_routes()
	var route_name := ExpeditionCatalog.route_text(ExpeditionCatalog.ROUTES[selected_index], "name", locale)
	_notice.text = _text("queued_note") % route_name
	_notice.show()
	_update_footer()
	if _notice_tween != null and _notice_tween.is_valid():
		_notice_tween.kill()
	_notice.modulate.a = 1.0
	_notice_tween = create_tween()
	_notice_tween.tween_interval(3.2)
	if not reduced_motion:
		_notice_tween.tween_property(_notice, "modulate:a", 0.0, UiTheme.duration("feedback_ms", false))
	_notice_tween.tween_callback(func() -> void:
		_notice.hide()
		_update_footer()
	)


func _navigate(to_log: bool) -> void:
	if _dialog.visible or showing_log == to_log:
		return
	showing_log = to_log
	_directory.visible = not showing_log
	_log.visible = showing_log
	if showing_log:
		_rebuild_log()
	_refresh_tabs()
	_update_footer()


func _refresh_tabs() -> void:
	_expeditions_tab.apply_kind("tab" if showing_log else "active_tab")
	_log_tab.apply_kind("active_tab" if showing_log else "tab")


func _rebuild_log() -> void:
	for child in _log_content.get_children():
		_log_content.remove_child(child)
		child.queue_free()
	var header := UiTheme.text(_text("log"), UiTheme.metric("type", "section_title"), "text", "display")
	_log_content.add_child(header)
	var description := UiTheme.text(_text("log_intro"), 16, "muted")
	description.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_log_content.add_child(description)
	_log_content.add_child(UiTheme.rule())
	if queued_routes.is_empty():
		_log_content.add_child(UiTheme.text(_text("empty"), 24, "text", "bold"))
		var note := UiTheme.text(_text("empty_note"), 15, "muted")
		note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_log_content.add_child(note)
	else:
		_log_content.add_child(UiTheme.text((_text("log_count") % queued_routes.size()).to_upper(), UiTheme.metric("type", "meta"), "good", "mono"))
		for index in queued_routes:
			var row := RouteButton.new()
			row.name = "QueuedRoute%d" % index
			_log_content.add_child(row)
			row.bind_route(ExpeditionCatalog.ROUTES[index], locale, false, true, _compact)
			row.pressed.connect(func() -> void:
				_select_route(index)
				_navigate(false)
				_route_buttons[index].grab_focus()
			)
	var back := _button("BackToExpeditions", _log_content, func() -> void:
		_navigate(false)
		_route_buttons[selected_index].grab_focus()
	)
	back.text = _text("back")
	back.size_flags_horizontal = SIZE_SHRINK_BEGIN


func _update_footer() -> void:
	var hints := not _compact and not showing_log
	_hint_switch.visible = hints
	_hint_open.visible = hints
	_footer.visible = hints or _notice.visible


func _toggle_locale() -> void:
	locale = "ko" if locale == "en" else "en"
	_refresh_copy()


func _toggle_motion() -> void:
	reduced_motion = not reduced_motion
	_refresh_copy()


func _input(event: InputEvent) -> void:
	if not is_instance_valid(_dialog) or _dialog.visible:
		return
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	if showing_log:
		if event.keycode == KEY_ESCAPE:
			_navigate(false)
			_route_buttons[selected_index].grab_focus()
			get_viewport().set_input_as_handled()
		return
	if event.keycode in [KEY_UP, KEY_DOWN]:
		var step := 1 if event.keycode == KEY_DOWN else -1
		_select_route(posmod(selected_index + step, _route_buttons.size()))
		_route_buttons[selected_index].grab_focus()
		get_viewport().set_input_as_handled()
	elif event.keycode in [KEY_ENTER, KEY_KP_ENTER]:
		var focused := get_viewport().gui_get_focus_owner()
		if focused == null or focused is RouteButton or focused == _preview.open_button:
			_open_briefing()
			get_viewport().set_input_as_handled()
