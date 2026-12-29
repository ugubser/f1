extends RefCounted
## Pairing is explicit. Use real text inputs for selection, keyboard focus
## and paste on the Mac. All other controls use the regular Drive HUD.
const Dash = preload("res://sf1000/dashboard.gd")
const SIZE := Vector2(684, 604)
var opened := false
var address: LineEdit
var hardware: LineEdit
var copied := false
var choosing_force := false
var choice := 0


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
	choosing_force = false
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
	if choosing_force and not dash.locked:
		match key:
			"force_back", "dash_done":
				choosing_force = false
			"force_enable":
				dash.arm(drive, Dash.Racing.MODES[choice])
				if dash.feedback:
					choosing_force = false
			"force/0", "force/1", "force/2":
				choice = int(key.right(1))
		drive.panel.hover = ""
		drive.panel.queue_redraw()
		return true
	match key:
		"tyre_check":
			dash.tyre_check(drive, Time.get_ticks_usec())
		"race_force":
			if dash.feedback:
				dash.hold()
			elif dash.usb and not dash.testing and dash.state == Dash.State.READY:
				choosing_force = true
				drive.panel.hover = ""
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
	if choosing_force and dash.usb and not dash.locked:
		_force(ui, dash, at)
		return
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
	if dash.testing:
		var elapsed := maxi(0, Time.get_ticks_usec() - dash.output.test_start)
		var high := (elapsed / Dash.USB.TEST_STEP_US) % 2 == 1
		var seconds := ceili(maxi(0, Dash.USB.TEST_LENGTH_US - elapsed) / 1000000.)
		ui.label(at + Vector2(32, 124), "DISPLAY CHECK     /     %d s left" % seconds, 14, ui.GREEN, true)
		var marker := "70 km/h    ·    Soft    ·    105°C" if high else "20 km/h    ·    Medium    ·    80°C"
		ui.label(at + Vector2(32, 164), marker, 20, ui.PAPER, true)
		var expected := "70% worn    ·    30% left" if high else "20% worn    ·    80% left"
		ui.label(at + Vector2(32, 199), expected, 18, ui.PAPER)
		ui.label(at + Vector2(32, 245), "Compare the tyre page at each speed. Your race stays paused.", 15, ui.MUTED)
		ui.chip("tyre_check", Rect2(at + Vector2(32, 273), Vector2(170, 43)), "Stop check", true)
		return
	var ready := dash.state == Dash.State.READY and not dash.stopping
	var racing := dash.feedback != null and not dash.stopping
	var tyre := "Recorded GP has no wear reading for your car."
	var rubber = Dash.Display.displayed_set(ui.view)
	if rubber:
		tyre = "%s    ·    %.1f%% worn    ·    %.1f%% left    ·    %d°C" % [
			rubber.compound.capitalize(), rubber.wear * 100., (1. - rubber.wear) * 100.,
			roundi(rubber.temperature)
		]
	var source := "PRACTICE ESTIMATE" if rubber and not ui.view.interactive else "DRIVE"
	ui.label(at + Vector2(32, 124), "TYRES     /     " + source, 13, ui.MUTED, true)
	ui.label(at + Vector2(32, 154), tyre, 17, ui.PAPER, true)
	ui.label(at + Vector2(32, 187), "Gear, speed, shift lights and lap times use the same USB connection.", 15, ui.MUTED)
	var note := "Keep Wi-Fi off on the rim. Force feedback is off."
	if dash.last_feedback:
		note = dash.last_feedback
	if racing:
		note = "%s enabled for your next run. Pause to turn it off." % dash.feedback.title
	if dash.note:
		note = dash.note
	ui.label(at + Vector2(32, 245), note, 15, ui.AMBER if dash.needs_attention or racing else ui.MUTED, racing)
	if not dash.stopping:
		ui.chip("output_off", Rect2(at + Vector2(32, 273), Vector2(154, 43)), "Turn off USB")
	if dash.needs_attention:
		ui.chip("usb", Rect2(at + Vector2(445, 273), Vector2(207, 43)), "Retry USB", true)
	elif ready:
		if not racing:
			ui.chip("tyre_check", Rect2(at + Vector2(197, 273), Vector2(157, 43)), "Check tyres")
		if OS.get_name() == "macOS" and "--ffb" not in OS.get_cmdline_user_args():
			var title := "Disable feedback" if racing else "Force feedback   ›"
			ui.chip("race_force", Rect2(at + Vector2(437, 273), Vector2(215, 43)), title)


func _force(ui, dash: Dash, at: Vector2):
	ui.label(at + Vector2(32, 39), "TS-XW     /     USB", 15, ui.GREEN, true)
	ui.label(at + Vector2(32, 82), "Force feedback", 29, ui.PAPER, true)
	ui.label(at + Vector2(32, 119), "Choose one effect for this run. Pausing turns it off.", 17, ui.MUTED)
	for i in Dash.Racing.MODES.size():
		ui.chip(
			"force/%d" % i, Rect2(at + Vector2(32 + 210 * i, 149), Vector2(200, 46)),
			Dash.Racing.NAMES[i], choice == i
		)
	var feel := [
		"Pulls toward centre as the tyres load up. Eases when grip drops.",
		"Resists turning the rim. The extra resistance fades at rest.",
		"One short vibration as a tyre crosses onto a kerb."
	]
	ui.label(at + Vector2(32, 229), feel[choice], 16, ui.PAPER, true)
	ui.label(at + Vector2(32, 260), "Feedback starts around 29 km/h and stays off in the pits.", 16, ui.MUTED)
	ui.draw_rect(Rect2(at + Vector2(32, 290), Vector2(620, 1)), ui.RAIL)
	ui.label(at + Vector2(32, 325), "EXPERIMENTAL     /     THE RIM CAN MOVE", 14, ui.AMBER, true)
	ui.label(at + Vector2(32, 359), "Secure the base and wait for calibration to finish.", 16, ui.PAPER)
	ui.label(at + Vector2(32, 390), "Keep both hands on the grips and the power plug within reach.", 16, ui.PAPER)
	ui.label(at + Vector2(32, 421), "Press Space to stop. Cut power if movement continues or feels wrong.", 16, ui.PAPER)
	var ready := dash.can_arm(ui.view)
	var help := "After enabling, choose Done and resume when ready."
	if not ready:
		help = "Connect and calibrate a TS-XW in wheel mode. Keep Drive in front."
		if dash.needs_attention or not FileAccess.file_exists(dash._race_path()):
			help = "Check the USB connection and the racing helper in Wheel Tools."
	ui.label(at + Vector2(32, 487), help, 15, ui.MUTED if ready else ui.AMBER)
	ui.chip("force_back", Rect2(at + Vector2(32, 525), Vector2(138, 48)), "Back   ·   Esc")
	if ready:
		var title: String = "Enable " + Dash.Racing.NAMES[choice].to_lower()
		ui.chip("force_enable", Rect2(at + Vector2(424, 525), Vector2(228, 48)), title, true)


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
