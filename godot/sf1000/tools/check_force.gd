extends SceneTree
## Stationary, operator-controlled check of the Windows condition effects.
const Force = preload("force.gd")
const Controls = preload("res://drive/controls.gd")
const HOLD_MS := 5000
const RAMP_MS := 800
const BUMP_HOLD_MS := 2000
const Surface = preload("res://drive/surface.gd")
var bumps := false
var series := false
var stage := 0
var available_at := 0
const EFFECTS := ["Spring", "Damper", "Kerb rumble"]
var off_text := "Spring off"
var force = Force.new()
var display
var controls
var started := -1
var last_tick := -1
var last_send := -1
var last_display := -1
var ready := false
var previously_down := true
var status: Label
var axis_text: Label
var screen_text: Label
var heading: Label
var bar: ColorRect
var maximum := 0.
var diagnostic := false
var d_down := false


func line(y: float, size: int, message: String, color := Color.WHITE) -> Label:
	var label := Label.new()
	label.position = Vector2(40, y)
	label.add_theme_font_size_override("font_size", size)
	label.modulate = color
	label.text = message
	root.add_child(label)
	return label


func _initialize():
	bumps = "--bumps" in OS.get_cmdline_user_args()
	series = "--series" in OS.get_cmdline_user_args()
	if series:
		bumps = false
	off_text = "Rumble off" if bumps else "Spring off"
	root.title = "Drive   /   TS-XW kerb check" if bumps else "Drive   /   TS-XW spring check"
	root.content_scale_size = Vector2i(800, 490)
	root.min_size = Vector2i(800, 490)
	root.size = Vector2i(800, 490)
	root.move_to_center.call_deferred()
	RenderingServer.set_default_clear_color(Color("#101925"))
	line(26, 15, "DRIVE    /    TS-XW    +    SF1000", Color("#79c9f9"))
	heading = line(66, 34, "Connecting to wheel...")
	status = line(127, 19, "Waiting for the calibrated steering axis.")
	axis_text = line(188, 18, "")
	var track := ColorRect.new()
	track.position = Vector2(40, 226)
	track.size = Vector2(720, 5)
	track.color = Color("#36495e")
	root.add_child(track)
	bar = ColorRect.new()
	bar.position = Vector2(398, 218)
	bar.size = Vector2(5, 21)
	bar.color = Color("#73f0bd")
	root.add_child(bar)
	if series:
		root.title = "Drive   /   TS-XW isolated effects"
		line(264, 19, "Centre the rim. Hold SPACE for 2 seconds per effect, then release.")
		line(295, 19, "Wait for Ready before each hold. Each starts at zero.")
	elif bumps:
		line(264, 19, "Centre the rim. Hold SPACE for a simulated kerb at 58 km/h.")
		line(295, 19, "Release SPACE to stop. Each hold lasts up to 2 seconds.")
	else:
		line(264, 19, "Centre the rim, then hold SPACE and turn gently a little either way.")
		line(295, 19, "Release SPACE to stop. Each hold lasts up to 5 seconds.")
	line(326, 17, "Keep the base secure. Stop if it pulls away from centre.", Color("#ffd68a"))
	screen_text = line(384, 17, "USB dashboard off", Color("#79c9f9"))
	if series:
		screen_text.text = "1   Spring              2   Damper              3   Kerb rumble"
		line(430, 17, "ESC    Exit")
	else:
		line(430, 17, "D    Toggle dashboard while released                     ESC    Exit")
	diagnostic = "--probe-only" in OS.get_cmdline_user_args()
	start.call_deferred()


func start():
	await create_timer(.6).timeout
	controls = Controls.new("user://viewer.cfg", true)
	if not wheel_present():
		heading.text = off_text
		status.text = "Connect and calibrate the TS-XW in Drive, then reopen this check."
		if diagnostic:
			quit(1)
		return
	var path := ProjectSettings.globalize_path("res://build/sf-force.exe")
	print("Calibrated TS-XW steering axis ", controls.binding.steering)
	if diagnostic:
		toggle_display()
		if not display:
			quit(1)
			return
		for i in 24:
			dashboard(i)
			await create_timer(.05).timeout
		var output := []
		var code := OS.execute(path, ["--probe"], output, true)
		print(output)
		display.poll()
		print("Concurrent USB display alive: ", not display.failed, " wheel present: ", wheel_present())
		quit(int(code != 0 or display.failed or not wheel_present()))
		return
	force.helper_name = "force feedback"
	var args := PackedStringArray(["--force", str(OS.get_process_id())])
	if series:
		args.append("--isolated")
	ready = force.start(path, args)
	if not ready:
		heading.text = off_text
		status.text = "Could not start sf-force.exe. Rebuild the Windows helpers."


func wheel_present() -> bool:
	if not controls or not controls.wheel or not controls.ready() or controls.device < 0:
		return false
	if controls.device not in Input.get_connected_joypads():
		return false
	var info := Input.get_joy_info(controls.device)
	return int(info.get("vendor_id", 0)) == 0x044f and int(info.get("product_id", 0)) == 0xb696


func toggle_display():
	if display:
		display.stop()
		display = null
		screen_text.text = "USB dashboard off"
		return
	var usb = preload("res://sf1000/usb.gd").new()
	if usb.start(ProjectSettings.globalize_path("res://build/sf1000.exe")):
		display = usb
		screen_text.text = "USB dashboard on    /    Stationary test in neutral"
	else:
		screen_text.text = "USB helper unavailable"


func dashboard(frame: int):
	var packet := "DRV2N".to_ascii_buffer()
	packet.resize(80)
	packet[7] = frame % 4
	packet.encode_s32(44, -1)
	packet.encode_s32(48, -1)
	packet.encode_s32(52, -2147483648)
	display.send_one(packet)


static func hold_start(since: int, now: int, gap: int, focused: bool, down: bool,
		was_down: bool, offset: float, duration := HOLD_MS) -> int:
	if not focused or not down or gap >= 80 or not is_finite(offset) or absf(offset) > .42:
		return -1
	if since >= 0:
		return since if now - since < duration else -1
	return now if not was_down and absf(offset) <= .10 else -1


static func bench_wave(elapsed_ms: int) -> Vector2i:
	var wave := Force.surface_bump(Surface.Kind.KERB, 16.)
	wave.x = roundi(wave.x * clampf(float(elapsed_ms) / RAMP_MS, 0., 1.))
	return wave if wave.x else Vector2i.ZERO


static func series_request(index: int, elapsed: int) -> Vector4i:
	var ramp := clampf(float(elapsed) / RAMP_MS, 0., 1.)
	match index:
		0: return Vector4i(roundi(800. * ramp), 0, 0, 0)
		1: return Vector4i(0, roundi(200. * ramp), 0, 0)
		2:
			var wave := bench_wave(elapsed)
			return Vector4i(0, 0, wave.x, wave.y)
	return Vector4i.ZERO


func reset_hold():
	if started >= 0:
		if not force.failed:
			force.send_strengths(Vector2i.ZERO)
		if series:
			var now := Time.get_ticks_msec()
			print("End ", EFFECTS[stage], " at ", Time.get_unix_time_from_system())
			if last_send - started >= 1200:
				stage += 1
			available_at = now + 1600
		print("Feedback released. Peak axis change from centre ", maximum)
	started = -1


func _process(_delta):
	if Input.is_key_pressed(KEY_ESCAPE):
		reset_hold()
		return true
	if diagnostic or not ready:
		return false
	force.poll()
	if force.failed or not wheel_present():
		reset_hold()
		ready = false
		heading.text = off_text
		heading.modulate = Color.WHITE
		status.text = "Wheel or helper disconnected. Close other wheel clients and restart."
		return false
	var now := Time.get_ticks_msec()
	var axis := Input.get_joy_axis(controls.device, controls.binding.steering)
	var offset: float = axis - controls.binding.centre
	var down := Input.is_physical_key_pressed(KEY_SPACE)
	var focused := root.has_focus()
	var duration := BUMP_HOLD_MS if bumps or series else HOLD_MS
	if series and (now < available_at or stage >= EFFECTS.size()):
		previously_down = true
		last_tick = now
		heading.text = "All three holds complete" if stage >= EFFECTS.size() else "Release SPACE"
		status.text = "Feedback off. Press Esc to exit." if stage >= EFFECTS.size() else "Feedback off. Waiting for the driver to release the wheel."
		return false
	var next := hold_start(started, now, now - last_tick, focused, down, previously_down, offset, duration)
	if next < 0:
		reset_hold()
	elif started < 0:
		started = next
		maximum = 0.
		if series:
			print("Begin ", EFFECTS[stage], " at ", Time.get_unix_time_from_system())
		print("Hold started. Kerb=", bumps, " dashboard=", display != null)
	previously_down = down or not focused
	last_tick = now
	axis_text.text = "Steering input   %+.1f%%" % (offset * 100.)
	bar.position.x = 398. + clampf(offset, -.5, .5) * 716.
	if started >= 0:
		maximum = maxf(maximum, absf(offset))
		var ramp := clampf(float(now - started) / RAMP_MS, 0., 1.)
		var strength := roundi(200. * ramp) if series and stage == 1 else roundi(800. * ramp)
		if now - last_send >= 16:
			if series:
				var cmd := series_request(stage, now - started)
				force.send_strengths(Vector2i(cmd.x, cmd.y), Vector2i(cmd.z, cmd.w))
			elif bumps:
				force.send_strengths(Vector2i.ZERO, bench_wave(now - started))
			else:
				force.send_strengths(Vector2i(strength, 0))
			last_send = now
		heading.text = "Kerb rumble requested" if bumps else "Spring requested"
		heading.modulate = Color("#73f0bd")
		status.text = "Request %.1f%%    /    %.1f s remaining" % [strength / 100., (duration - now + started) / 1000.]
	else:
		heading.text = off_text
		heading.modulate = Color.WHITE
		status.text = "Release SPACE and centre the wheel to reset." if down or absf(offset) > .10 else "Ready. Hold SPACE to test."
		if not series and focused and not down and Input.is_physical_key_pressed(KEY_D) and not d_down:
			toggle_display()
	if series and now >= available_at and stage < EFFECTS.size():
		heading.text = "%d / 3    %s" % [stage + 1, EFFECTS[stage]]
	d_down = Input.is_physical_key_pressed(KEY_D)
	if display:
		display.poll()
		if display.failed:
			screen_text.text = "USB dashboard unavailable. Press D to clear."
		elif focused and now - last_display >= 50:
			dashboard(display.frame)
			display.frame += 1
			last_display = now
	return false


func _finalize():
	reset_hold()
	force.stop()
	if display:
		display.stop()
