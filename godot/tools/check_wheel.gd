extends "res://panel.gd"
## Offline, read-only check using the same Godot input backend as Drive.
## Never dump the USB registry or controller metadata to disk or the log.
const Wheel = preload("res://drive/wheel.gd")
const AMBER := Color("ffc860")
const RAIL := Color("344156")
const BASE := Vector2(1280., 800.)
const SWITCH_BACKEND := 29
const OPEN_DRIVE := 30
var device := -1
var pads: Array[int] = []
var usb: Array[int] = []
var checked := false
var meta := {}
var sample := PackedFloat32Array()
var low := PackedFloat32Array()
var high := PackedFloat32Array()
var held: Array[int] = []
var seen: Array[int] = []
var feedback := ""
var args := OS.get_cmdline_user_args()
var backend := "IOKit" if "--iokit" in args else "Standard"
var version := str(ProjectSettings.get_setting("application/config/version"))


# One USB node per +-o line. Only retain Thrustmaster product numbers.
static func usb_products(registry: String) -> Array[int]:
	var result: Array[int] = []
	var vendor := -1
	var product := -1
	for line in (registry + "\n+-o ").split("\n"):
		if "+-o " in line:
			if vendor == Wheel.VENDOR and product > 0 and product <= 0xffff:
				result.append(product)
			vendor = -1
			product = -1
		elif '"idVendor" = ' in line:
			vendor = _number(line.get_slice(" = ", 1))
		elif '"idProduct" = ' in line:
			product = _number(line.get_slice(" = ", 1))
	return result


static func _number(value: String) -> int:
	value = value.strip_edges().to_lower()
	return value.hex_to_int() if value.is_valid_hex_number(true) else value.to_int()


static func info(name: String, data: Dictionary) -> Dictionary:
	return {
		"wheel": Wheel.recognised(name, data),
		"usb": "%04x:%04x" % [int(data.get("vendor_id", 0)), int(data.get("product_id", 0))],
		"mapping": "Gamepad" if data.get("mapping_handled", false) else "Raw joystick"
	}


func _ready():
	setup(null)
	get_window().title = "Drive   ·   Wheel Check   " + version
	Engine.max_fps = 30
	for values in [sample, low, high]:
		values.resize(JOY_AXIS_MAX)
	Input.joy_connection_changed.connect(_changed)
	refresh()


func _changed(_id: int, _connected: bool):
	refresh.call_deferred()


func refresh():
	usb.clear()
	checked = false
	if OS.get_name() == "macOS":
		var registry := []
		var status := OS.execute("/usr/sbin/ioreg", ["-p", "IOUSB", "-l", "-w", "0"], registry)
		if status == 0 and not registry.is_empty():
			checked = true
			usb = usb_products(registry[0])
	pads = Input.get_connected_joypads()
	var candidate := -1
	for id in pads:
		if Wheel.recognised(Input.get_joy_name(id), Input.get_joy_info(id)):
			candidate = id
			break
	# Don't record button activity from another device unless the user
	# explicitly switches to it, even when the only device is a flight stick.
	select(candidate)


func select(id: int):
	device = id
	meta = {} if id < 0 else info(Input.get_joy_name(id), Input.get_joy_info(id))
	reset()


func reset():
	feedback = ""
	held.clear()
	seen.clear()
	if device >= 0:
		for button_id in JOY_BUTTON_MAX:
			if Input.is_joy_button_pressed(device, button_id):
				held.append(button_id)
	for i in JOY_AXIS_MAX:
		sample[i] = Input.get_joy_axis(device, i) if device >= 0 else 0.
		low[i] = sample[i]
		high[i] = sample[i]
	queue_redraw()


func _input(event):
	if event is InputEventJoypadMotion and device >= 0 and event.device == device:
		# A fast press can reach its peak and release within one display frame.
		var i: int = event.axis
		if i < 0 or i >= JOY_AXIS_MAX:
			return
		sample[i] = event.axis_value
		low[i] = minf(sample[i], low[i])
		high[i] = maxf(sample[i], high[i])
		queue_redraw()
	elif event is InputEventJoypadButton and device >= 0 and event.device == device:
		if event.pressed:
			if event.button_index not in held:
				held.append(event.button_index)
			if event.button_index not in seen:
				seen.append(event.button_index)
		else:
			held.erase(event.button_index)
		queue_redraw()
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ESCAPE:
			get_tree().quit()
	elif (
		event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	):
		act(hit_test(event.position - (size - BASE) * .5))


func act(key: String):
	match key:
		"next":
			var i := pads.find(device) + 1
			select(pads[i] if i < pads.size() else -1)
		"copy":
			if DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
				DisplayServer.clipboard_set(report())
				feedback = "Report copied. Paste it into your session if needed."
			else:
				feedback = "Clipboard unavailable."
			queue_redraw()
		"scan":
			refresh()
		"reset":
			reset()
		"backend":
			get_tree().quit(SWITCH_BACKEND)
		"drive":
			get_tree().quit(OPEN_DRIVE)


func usb_text() -> String:
	if not checked:
		return "USB scan unavailable"
	if usb.is_empty():
		return "No Thrustmaster USB device"
	var ids := PackedStringArray()
	for product in usb:
		ids.append("044f:%04x" % product)
	return ", ".join(ids)


func report() -> String:
	var lines := PackedStringArray(
		[
			"Drive Wheel Check " + version + " · " + OS.get_name() + " · " + backend,
			"Thrustmaster USB  " + usb_text(),
			"Godot %s  ·  %d controller(s)" % [Engine.get_version_info().string, pads.size()]
		]
	)
	if not meta.is_empty():
		lines.append("Selected  %s  ·  %s  ·  wheel hint %s" % [meta.usb, meta.mapping, meta.wheel])
		lines.append("Axis     low     now    high")
		for i in JOY_AXIS_MAX:
			lines.append("A%d    %+.3f  %+.3f  %+.3f" % [i, low[i], sample[i], high[i]])
		lines.append("Buttons seen  " + str(seen))
	return "\n".join(lines)


func _message() -> String:
	if 0xb691 in usb:
		return "Startup mode detected. Close this window and open Prepare TS-XW.command."
	if device >= 0:
		return "Once the rim stops, turn both ways. Test each pedal, then the paddles."
	if not pads.is_empty():
		return "No wheel recognised. Choose another controller to check a generic USB name."
	if checked and usb.is_empty():
		return "Check the power and USB data cable. Unlock your Mac and allow the accessory if prompted."
	return "No controller in Godot. Try the other input mode, then check the connection again."


func _draw():
	buttons.clear()
	draw_rect(Rect2(Vector2.ZERO, size), INK)
	draw_set_transform((size - BASE) * .5)
	label(Vector2(64, 57), "DRIVE     /     TS-XW     /     " + version, 15, GREEN, true)
	label(Vector2(62, 113), "Wheel and pedals", 37, Color.WHITE, true)
	label(Vector2(64, 152), _message(), 19, AMBER if device < 0 else MUTED)
	if "--iokit" in args or "--standard" in args:
		var other := "Standard" if backend == "IOKit" else "IOKit"
		chip("backend", Rect2(1017, 63, 198, 48), "Try " + other + " input")
	box(Rect2(64, 185, 1152, 122), PANEL, 14)
	label(Vector2(88, 221), "USB   /   THRUSTMASTER", 14, MUTED, true)
	draw_string(bold, Vector2(88, 268), usb_text(), HORIZONTAL_ALIGNMENT_LEFT, 370, 19, Color.WHITE)
	draw_rect(Rect2(465, 207, 1, 76), RAIL)
	label(
		Vector2(492, 221),
		"GODOT    /    %s    /    %d DETECTED" % [backend.to_upper(), pads.size()],
		14,
		MUTED,
		true
	)
	var text := "No controller selected" if device < 0 else Input.get_joy_name(device)
	if text.strip_edges().is_empty():
		text = "USB controller   ·   " + meta.usb
	draw_string(bold, Vector2(492, 268), text, HORIZONTAL_ALIGNMENT_LEFT, 495, 19, Color.WHITE)
	if not pads.is_empty():
		chip(
			"next",
			Rect2(1000, 231, 192, 47),
			"Switch device   ›" if device >= 0 else "Choose device   ›"
		)
	label(Vector2(64, 354), "RAW AXES", 15, Color.WHITE, true)
	label(
		Vector2(188, 354),
		"Green shows the range travelled. The white marker follows your input.",
		16,
		MUTED
	)
	if device >= 0:
		chip("reset", Rect2(1035, 324, 181, 43), "Reset ranges")
	for i in JOY_AXIS_MAX:
		var origin := Vector2(64 + int(i / 5) * 598, 404 + (i % 5) * 41)
		var moved := high[i] - low[i] > .08
		label(origin, "A%d" % i, 17, GREEN if moved else MUTED, true)
		var bar := origin + Vector2(52, -11)
		draw_rect(Rect2(bar, Vector2(406, 8)), RAIL)
		draw_rect(Rect2(bar + Vector2(203, -3), Vector2(1, 14)), MUTED)
		if device >= 0:
			draw_rect(
				Rect2(bar + Vector2(203 * (low[i] + 1), 0), Vector2(203 * (high[i] - low[i]), 8)),
				GREEN
			)
			draw_rect(
				Rect2(bar + Vector2(203 * (sample[i] + 1) - 2, -5), Vector2(4, 18)), Color.WHITE
			)
		label(
			origin + Vector2(490, 0),
			"%+.2f" % sample[i] if device >= 0 else "—",
			17,
			Color.WHITE,
			true
		)
	label(Vector2(64, 620), "BUTTONS DOWN", 14, MUTED, true)
	draw_string(
		bold,
		Vector2(219, 620),
		"—" if held.is_empty() else str(held),
		HORIZONTAL_ALIGNMENT_LEFT,
		976,
		17,
		GREEN
	)
	draw_rect(Rect2(64, 650, 1152, 1), RAIL)
	chip("scan", Rect2(64, 682, 167, 48), "Check again")
	chip("copy", Rect2(246, 682, 167, 48), "Copy report")
	if "--can-drive" in args:
		chip("drive", Rect2(977, 682, 239, 48), "Open Drive   ›", true)
	var note := "Local check only. No serial numbers or personal settings in the report."
	label(Vector2(64, 763), feedback if feedback else note, 15, GREEN if feedback else MUTED)
