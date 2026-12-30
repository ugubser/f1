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
	if (dash.locked or dash.stopping) and key not in ["copy_pauses", "dash_done"]:
		return true
	if key.begins_with("force/"):
		dash.choose_mode(drive, key.trim_prefix("force/"))
		drive.panel.queue_redraw()
		return true
	match key:
		"tyre_check":
			dash.tyre_check(drive, Time.get_ticks_usec())
		"pair":
			if not dash.usb:
				dash.connect_rim(address.text, hardware.text)
		"usb":
			_fields_visible(false)
			dash.connect_usb(true)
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
			if dash.testing:
				dash.hold()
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
	var tuning := dash.usb and dash.can_tune_rumble(ui.view)
	var status := dash.status(true)
	var tint: Color = ui.AMBER if failed else (ui.GREEN if active else ui.MUTED)
	ui.draw_string(
		ui.bold, at + Vector2(253, 78), status, HORIZONTAL_ALIGNMENT_RIGHT, 399, 15, tint
	)
	if dash.locked:
		ui.label(at + Vector2(32, 137), dash.note, 16, ui.AMBER, true)
	elif dash.usb:
		_usb(ui, dash, at, tuning)
	else:
		_wifi(ui, dash, at)
	var offset := 33 if tuning else 0
	ui.draw_rect(Rect2(at + Vector2(32, 345 + offset), Vector2(620, 1)), ui.RAIL)
	ui.label(at + Vector2(32, 383 + offset), "RECENT PAUSES", 14, ui.PAPER, true)
	if history.recent.is_empty():
		ui.label(
			at + Vector2(32, 433 + offset),
			"Pause reasons will appear here when you stop driving.",
			16,
			ui.MUTED
		)
	else:
		if DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
			ui.chip(
				"copy_pauses",
				Rect2(at + Vector2(505, 358 + offset), Vector2(147, 36)),
				"Copied" if copied else "Copy recent"
			)
		for i in history.recent.size():
			var parts: PackedStringArray = history.recent[i].split("    ")
			if parts.size() < 7:
				continue
			var row := at + Vector2(32, 427 + offset + i * (26 if tuning else 32))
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


func _rumble(ui, at: Vector2, effect: String, title: String):
	var selected: int = ui.view.controls.saved_index(effect + "_strength", Dash.Racing.STRENGTHS.size(), 0)
	ui.label(at + Vector2(0, 24), title, 15, ui.PAPER, true)
	for i in Dash.Racing.STRENGTHS.size():
		ui.chip("force/%s/%d" % [effect, i], Rect2(at + Vector2(94 + 70 * i, 0), Vector2(63, 37)),
			Dash.Racing.STRENGTHS[i], selected == i)


func _usb(ui, dash: Dash, at: Vector2, tuning: bool):
	if dash.testing:
		var elapsed: int = dash.output.test_elapsed
		var phase: int = dash.output.test_phase
		var wear: int = Dash.USB.TEST_WEAR[phase]
		var seconds := ceili(maxi(0, Dash.USB.TEST_LENGTH_US - elapsed) / 1000000.)
		ui.label(at + Vector2(32, 124), "DISPLAY CHECK     /     %d s left" % seconds, 14, ui.GREEN, true)
		var marker := "%d km/h    ·    %s    ·    %d°C" % [
			wear, "Soft" if phase == 1 else "Medium", Dash.USB.TEST_TEMP[phase]
		]
		ui.label(at + Vector2(32, 164), marker, 20, ui.PAPER, true)
		var expected := "Wheel %d%% left    ·    Drive %d%% worn" % [100 - wear, wear]
		ui.label(at + Vector2(32, 199), expected, 18, ui.PAPER)
		var hint := "Compare the tyre page at each speed. Your race stays paused."
		if phase >= 2:
			hint = "At 2 km/h, life stays at 98% while temperature changes from 93°C to 105°C."
		ui.label(at + Vector2(32, 245), hint, 15, ui.MUTED)
		ui.chip("tyre_check", Rect2(at + Vector2(32, 273), Vector2(170, 43)), "Stop check", true)
		return
	var ready := dash.state == Dash.State.READY and not dash.stopping
	var tyre := "Recorded GP has no wear reading for your car."
	var rubber = Dash.Display.displayed_set(ui.view)
	if rubber:
		tyre = "%s    ·    %d%% left    ·    %d°C" % [
			rubber.compound.capitalize(), rubber.remaining,
			roundi(rubber.temperature)
		]
	var source := "PRACTICE ESTIMATE" if rubber and not ui.view.interactive else "DRIVE"
	if rubber:
		source += "    ·    %.1f%% worn" % (100. * rubber.wear)
	ui.label(at + Vector2(32, 118), "TYRES     /     " + source, 13, ui.MUTED, true)
	ui.label(at + Vector2(32, 144), tyre, 17, ui.PAPER, true)
	if rubber and ready and dash.output is Dash.USB and dash.output.lap_id == ui.view.car.lap.get_instance_id():
		ui.draw_string(ui.bold, at + Vector2(342, 144), dash.output.sent_tyres(),
			HORIZONTAL_ALIGNMENT_RIGHT, 310, 16, ui.PAPER)
	var note := "Keep Wi-Fi off on the rim."
	if ready and OS.get_name() == "macOS" and "--ffb" not in OS.get_cmdline_user_args():
		ui.label(at + Vector2(32, 177), "FORCE FEEDBACK", 13, ui.MUTED, true)
		if dash.last_steering:
			ui.draw_string(ui.font, at + Vector2(262, 177), dash.last_steering,
				HORIZONTAL_ALIGNMENT_RIGHT, 390, 14, ui.MUTED)
		var choices := ["all", "spring", "damper", "kerb", "collision", "off"]
		for i in choices.size():
			var key: String = choices[i]
			var title: String = "Off" if key == "off" else Dash.Racing.NAMES[Dash.Racing.MODES.find(key)]
			ui.chip(
				"force/" + key, Rect2(at + Vector2(32 + 105 * i, 189), Vector2(95, 39)),
				title, dash.mode == key
			)
		if dash.mode == "off":
			note = "Display only. The wheel will still show race data."
		elif not dash.can_run(ui.view):
			note = "Select a calibrated TS-XW in wheel mode for steering feedback."
		else:
			if tuning:
				note = "Vibration strength is saved for this wheel. Start with 1.5× for a stronger hit."
			elif dash.mode in ["spring", "damper"]:
				note = "Firm builds resistance sooner." if dash.firm else "Standard uses gentler steering."
			else:
				note = "Select Firm to adjust vibration strength."
		if dash.last_feedback:
			note = dash.last_feedback
	elif ready:
		ui.label(at + Vector2(32, 190), "Gear, speed, shift lights and lap times share the USB connection.", 15, ui.MUTED)
	elif dash.base.pending:
		note = "Keep clear while the wheel calibrates."
	if dash.note:
		note = dash.note
	ui.label(at + Vector2(32, 253), note, 15, ui.AMBER if dash.needs_attention or dash.feedback_lost else ui.MUTED)
	if tuning:
		if dash.mode in ["all", "kerb"]:
			_rumble(ui, at + Vector2(32, 268), "kerb", "Kerbs")
		if dash.mode in ["all", "collision"]:
			_rumble(ui, at + Vector2(355 if dash.mode == "all" else 32, 268), "collision", "Collisions")
		at.y += 47
	if not dash.stopping and not dash.base.pending:
		ui.chip("output_off", Rect2(at + Vector2(32, 273), Vector2(154, 43)), "Turn off USB")
	if dash.needs_attention:
		ui.chip("usb", Rect2(at + Vector2(445, 273), Vector2(207, 43)), "Retry USB", true)
	elif ready:
		ui.chip("tyre_check", Rect2(at + Vector2(197, 273), Vector2(157, 43)), "Check tyres")
		if OS.get_name() == "macOS" and "--ffb" not in OS.get_cmdline_user_args() and dash.mode in ["all", "spring", "damper", "kerb", "collision"]:
			ui.chip("force/standard", Rect2(at + Vector2(410, 273), Vector2(116, 43)), "Standard", not dash.firm)
			ui.chip("force/firm", Rect2(at + Vector2(536, 273), Vector2(116, 43)), "Firm", dash.firm)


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
	var text := "   SF1000   ›"
	if dash.feedback:
		text = "   FFB on   ›" if not dash.stopping else "   Stopping"
		color = ui.AMBER
	ui.chip("dashboard", rect, text)
	ui.draw_circle(rect.position + Vector2(15, rect.size.y * .5), 4, color)
