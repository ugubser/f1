extends RefCounted
## Pairing is explicit. Use real text inputs for selection, keyboard focus
## and paste on the Mac. All other controls use the regular Drive HUD.
const Dash = preload("res://sf1000/dashboard.gd")
const SIZE := Vector2(684, 604)
var opened := false
var address: LineEdit
var hardware: LineEdit
var copied := false


func _field(ui, hint: String) -> LineEdit:
	var field := LineEdit.new()
	field.placeholder_text = hint
	field.accessibility_name = hint
	field.size = Vector2(301, 47)
	field.max_length = 48
	field.clear_button_enabled = true
	field.select_all_on_focus = true
	field.context_menu_enabled = true
	field.add_theme_font_size_override("font_size", 17)
	field.add_theme_color_override("font_color", ui.PAPER)
	field.add_theme_color_override("font_placeholder_color", Color("8293ac"))
	for part in ["normal", "focus"]:
		var style := StyleBoxFlat.new()
		style.bg_color = ui.SURFACE
		style.set_content_margin_all(12)
		style.set_corner_radius_all(8)
		style.border_color = ui.GREEN if part == "focus" else ui.RAIL
		style.set_border_width_all(1)
		field.add_theme_stylebox_override(part, style)
	ui.add_child(field)
	return field


func open(drive):
	if not drive.paused or drive.controls.wizard:
		return
	var ui = drive.panel
	if not address:
		address = _field(ui, "192.168.1.50")
		hardware = _field(ui, "02:00:00:01:0a:fe")
		address.text_submitted.connect(func(_text): hardware.grab_focus())
		hardware.text_submitted.connect(func(_text): action(drive, "pair"))
	if drive.interactive:
		drive.interactive.buttons.release()
	opened = true
	copied = false
	address.text = drive.dashboard.pair.ip
	hardware.text = drive.dashboard.pair.mac
	_fields_visible(not drive.dashboard.usb and not drive.dashboard.locked)
	ui.hover = ""
	ui.queue_redraw()


func _fields_visible(showing: bool):
	if address:
		address.visible = showing
		hardware.visible = showing


func close():
	opened = false
	_fields_visible(false)


func action(drive, key: String) -> bool:
	if not opened:
		if key != "dashboard":
			return false
		open(drive)
		return true
	var dash: Dash = drive.dashboard
	if dash.locked and key not in ["copy_pauses", "dash_done"]:
		return true
	match key:
		"pair":
			if not dash.usb:
				dash.connect_rim(address.text, hardware.text)
		"usb":
			_fields_visible(false)
			dash.connect_usb()
		"output_off":
			dash.disable()
			_fields_visible(true)
		"forget":
			dash.forget()
			address.clear()
			hardware.clear()
		"copy_pauses":
			DisplayServer.clipboard_set("\n".join(drive.history.recent))
			copied = true
		"dash_done":
			close()
	drive.panel.queue_redraw()
	return true


func handle(drive, event: InputEvent) -> bool:
	if not opened:
		return false
	if event is InputEventKey:
		if event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
			action(drive, "dash_done")
		return true
	return event is InputEventJoypadButton


func draw(ui):
	var dash: Dash = ui.view.dashboard
	var history = ui.view.history
	var at: Vector2 = (ui.size - SIZE) * .5
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), Color(.01, .02, .05, .6))
	ui.box(Rect2(at, SIZE), ui.PANEL, 16)
	var route := "STOP" if dash.locked else ("USB" if dash.usb else "WI-FI")
	ui.label(at + Vector2(32, 39), "SF1000     /     " + route, 15, ui.GREEN, true)
	ui.label(at + Vector2(31, 80), "Wheel display", 29, ui.PAPER, true)
	var active := dash.state == Dash.State.READY
	var failed := dash.needs_attention
	var status := dash.status(true)
	var tint: Color = ui.AMBER if failed else (ui.GREEN if active else ui.MUTED)
	ui.draw_string(
		ui.bold, at + Vector2(253, 78), status, HORIZONTAL_ALIGNMENT_RIGHT, 399, 15, tint
	)
	if dash.locked:
		ui.label(at + Vector2(32, 137), dash.note, 16, ui.AMBER, true)
	elif dash.usb:
		_usb(ui, dash, at)
	else:
		_wifi(ui, dash, at)
	ui.draw_rect(Rect2(at + Vector2(32, 345), Vector2(620, 1)), ui.RAIL)
	ui.label(at + Vector2(32, 383), "RECENT PAUSES", 14, ui.PAPER, true)
	if history.recent.is_empty():
		ui.label(
			at + Vector2(32, 433),
			"Pause reasons will appear here when you stop driving.",
			16,
			ui.MUTED
		)
	else:
		if DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
			ui.chip(
				"copy_pauses",
				Rect2(at + Vector2(505, 358), Vector2(147, 36)),
				"Copied" if copied else "Copy recent"
			)
		for i in history.recent.size():
			var parts: PackedStringArray = history.recent[i].split("    ")
			if parts.size() < 7:
				continue
			var row := at + Vector2(32, 427 + i * 32)
			ui.label(row, parts[0].right(8), 14, ui.MUTED)
			ui.draw_string(
				ui.bold,
				row + Vector2(83, 0),
				parts[1],
				HORIZONTAL_ALIGNMENT_LEFT,
				239,
				15,
				ui.PAPER
			)
			ui.draw_string(
				ui.font,
				row + Vector2(325, 0),
				"%s   ·   %s   ·   %s" % [parts[2], parts[4], parts[6]],
				HORIZONTAL_ALIGNMENT_RIGHT,
				295,
				14,
				ui.MUTED
			)
	var footer := "Pairing and pause history stay on this device."
	if not history.writable:
		footer = "Pause history could not be saved."
	ui.label(at + Vector2(32, 556), footer, 14, ui.MUTED)
	ui.chip("dash_done", Rect2(at + Vector2(482, 525), Vector2(170, 48)), "Done   ·   Esc", true)


func _usb(ui, dash: Dash, at: Vector2):
	ui.label(at + Vector2(32, 119), "Connect the TS-XW by USB and turn off Wi-Fi on the rim.", 16, ui.PAPER)
	ui.label(at + Vector2(32, 163), "Gear, speed, rev lights and lap timing", 17, ui.PAPER, true)
	ui.label(at + Vector2(32, 193), "Choose Interactive for tyre wear, temperature and race flags.", 16, ui.MUTED)
	var note := dash.note if dash.note else "Display only. Turn off USB to set up Wi-Fi instead."
	ui.label(at + Vector2(32, 251), note, 15, ui.AMBER if dash.needs_attention else ui.MUTED)
	ui.chip("output_off", Rect2(at + Vector2(32, 273), Vector2(166, 43)), "Turn off USB")
	if dash.needs_attention:
		ui.chip("usb", Rect2(at + Vector2(445, 273), Vector2(207, 43)), "Retry USB", true)


func _wifi(ui, dash: Dash, at: Vector2):
	var active := dash.state == Dash.State.READY
	var failed := dash.needs_attention
	if OS.get_name() in ["macOS", "Windows"]:
		ui.chip("usb", Rect2(at + Vector2(501, 11), Vector2(151, 40)), "Use USB")
	ui.label(
		at + Vector2(32, 117),
		"Enable UDP on the rim. Enter the addresses from its Wi-Fi page.",
		16,
		ui.PAPER
	)
	ui.label(at + Vector2(32, 161), "IP address", 14, ui.MUTED, true)
	ui.label(at + Vector2(351, 161), "Wi-Fi MAC address", 14, ui.MUTED, true)
	address.position = at + Vector2(32, 174)
	hardware.position = at + Vector2(351, 174)
	var message := dash.note
	if not message:
		message = "Drive sends to one matched address. The display does not confirm delivery."
	ui.label(at + Vector2(32, 251), message, 15, ui.AMBER if failed else ui.MUTED)
	var busy := dash.state == Dash.State.CHECKING
	if dash.pair.ip or active:
		ui.chip("forget", Rect2(at + Vector2(32, 273), Vector2(118, 43)), "Forget")
	if busy or active or failed:
		ui.chip(
			"output_off",
			Rect2(at + Vector2(291, 273), Vector2(144, 43)),
			"Cancel" if busy else ("Turn off" if active else "Dismiss")
		)
	if not busy:
		ui.chip(
			"pair",
			Rect2(at + Vector2(445, 273), Vector2(207, 43)),
			"Reconnect" if active else "Pair & enable",
			true
		)


func indicator(ui, rect: Rect2):
	var dash: Dash = ui.view.dashboard
	var color: Color = ui.MUTED
	if dash.state == Dash.State.READY:
		color = ui.GREEN
	if dash.needs_attention or dash.state in [Dash.State.CHECKING, Dash.State.UNPAIRED]:
		color = ui.AMBER
	ui.chip("dashboard", rect, "   SF1000   ›")
	ui.draw_circle(rect.position + Vector2(15, rect.size.y * .5), 4, color)
