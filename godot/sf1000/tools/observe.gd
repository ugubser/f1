extends SceneTree
## Local observer for an unmodified Drive 0.48.0 game pack. Never modifies controls.
var viewer
var display
var display_note := ""
var instance := 0
var was_active := false
var trigger := ""
var cause := ""
var banner: Label
var log_file: FileAccess
var race_mode := ""
var race_time := 0.
var lap := 0
var last_speed := 0
var active_device := -1


func _initialize():
	start_check.call_deferred()


func _finalize():
	if display:
		display.stop()


func start_check():
	if str(ProjectSettings.get_setting("application/config/version")) != "0.48.0":
		push_error("This pause observer requires Drive 0.48.0.")
		quit(1)
		return
	var home := OS.get_environment("HOME")
	if (
		not home.get_file().begins_with("drive-check.")
		or not OS.get_user_data_dir().begins_with(home + "/")
	):
		push_error("Could not isolate game preferences.")
		quit(1)
		return
	var path := OS.get_environment("DRIVE_CHECK_LOG")
	log_file = FileAccess.open(
		path, FileAccess.READ_WRITE if FileAccess.file_exists(path) else FileAccess.WRITE
	)
	if not log_file:
		push_error("Cannot create the pause log beside the launcher.")
		quit(1)
		return
	log_file.seek_end()
	record("Drive 0.48.0 opened")
	if OS.get_environment("DRIVE_DISPLAY_REQUESTED") == "1":
		start_display()
	viewer = load("res://main.tscn").instantiate()
	root.add_child(viewer)
	current_scene = viewer
	create_banner()
	root.window_input.connect(observe_input)
	Input.joy_connection_changed.connect(controllers)
	# Sample before and after the simulation without intercepting its input.
	process_frame.connect(sample)
	RenderingServer.frame_pre_draw.connect(sample)
	sample()


func start_display():
	var ip := OS.get_environment("DRIVE_DISPLAY")
	if ip:
		var script = load(
			get_script().resource_path.get_base_dir().get_base_dir().path_join("display.gd")
		)
		if script and script.can_instantiate():
			display = script.new()
		if display and display.open(ip):
			record("SF1000 output enabled    F1 2020    20 Hz")
			display_note = "SF1000    ·    Telemetry starts when you drive"
		else:
			display = null
	if not display:
		display_note = "SF1000 unavailable    ·    Pause diagnostics only"
		record(display_note)


func create_banner():
	var layer := CanvasLayer.new()
	layer.layer = 50
	root.add_child(layer)
	banner = Label.new()
	banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	banner.position = Vector2(42, 76)
	banner.size = Vector2(480, 32)
	banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	banner.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	banner.add_theme_font_size_override("font_size", 16)
	banner.add_theme_color_override("font_color", Color("ffe0a3"))
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color("101622f6")
	bg.set_corner_radius_all(7)
	banner.add_theme_stylebox_override("normal", bg)
	banner.hide()
	layer.add_child(banner)


func record(text: String):
	var line := Time.get_datetime_string_from_system(false, true) + "    " + text
	log_file.store_line(line)
	log_file.flush()
	print(line)


func mode(d) -> String:
	if d.interactive:
		return "Interactive"
	if d.gp:
		return "Recorded GP"
	if d.trial:
		return "Time trial"
	if d.practice:
		return "Corner practice"
	return "Solo"


func observe_input(e: InputEvent):
	if not is_instance_valid(viewer) or not viewer.drive:
		return
	var d = viewer.drive
	if d.paused:
		return
	# Classify only shortcuts that can pause Drive. Never save keys or button numbers.
	if (
		e is InputEventJoypadButton
		and e.pressed
		and d.controls.wheel
		and e.device == d.controls.device
	):
		if e.button_index == d.controls.auxiliary("pause_button"):
			trigger = "Wheel pause button"
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
		var transform: Transform2D = d.panel.get_viewport_transform()
		if (
			transform.determinant()
			and d.panel.hit_test(transform.affine_inverse() * e.position) == "pause"
		):
			trigger = "Pause clicked"
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.keycode in [KEY_SPACE, KEY_ENTER, KEY_KP_ENTER, KEY_ESCAPE]:
			trigger = "Keyboard pause"
		if e.keycode == KEY_R:
			trigger = "Restart" if e.shift_pressed else "Recovery requested"
		if e.keycode == KEY_V:
			trigger = "Driver views"
		if e.keycode == KEY_P and d.trial:
			trigger = "Corner selection"
	if trigger:
		sample.call_deferred()


func controllers(id: int, connected: bool):
	if not connected and active_device >= 0 and id == active_device and was_active:
		trigger = "Controller disconnected"
		sample.call_deferred()


func simulation_stop(d) -> String:
	if d.car.stopped:
		if d.interactive and d.interactive.sim.contact.crash:
			return "Car contact"
		return "Barrier impact" if d.car.crashed else "Off track"
	if (d.event_race and d.event_race.finished) or (d.trial and d.trial.finished):
		return "Finish"
	if d.practice and d.practice.finished:
		return "Corner finished"
	return ""


func explanation(d) -> String:
	var incident := simulation_stop(d)
	if incident:
		return incident
	if (
		d.controls.disconnected
		or trigger == "Controller disconnected"
		or d.reason.begins_with("Controller reconnected")
	):
		return "Controller disconnected"
	if d.gp and d.gp.feed.interruption:
		return "Recording interrupted"
	if d.trial and d.trial.interruption:
		return "Trial recording interrupted"
	return input_stop(d)


func input_stop(d) -> String:
	if d.views.editing:
		return "Driver views"
	if d.choosing:
		return "Corner selection"
	if trigger:
		return trigger
	if not d.focused or d.reason == "Window lost focus":
		return "Window lost focus"
	if d.reason in ["Back on track", "Track blocked. Restart from the grid."]:
		return "Recovery requested"
	return "Unclassified pause" if d.started else "Restart"


func sample():
	if not is_instance_valid(viewer):
		if display:
			display.hold()
		return
	var d = viewer.drive
	if display:
		display.update(d, Time.get_ticks_usec())
	if not d:
		instance = 0
		banner.hide()
		return
	if d.get_instance_id() != instance:
		instance = d.get_instance_id()
		was_active = false
		cause = ""
		trigger = ""
		active_device = -1
	if not d.paused:
		if not was_active:
			cause = ""
			race_mode = mode(d)
			record("%s    %s    Driving" % [d.track.title, race_mode])
		active_device = d.controls.device
		race_time = d.car.running_time
		lap = d.car.lap.number
		last_speed = roundi(d.car.speed * 3.6)
	elif was_active:
		cause = explanation(d)
		var location := "Lap %d" % lap if lap else "Out lap"
		record(
			(
				"%s    %s    %s    %.2f s    %d km/h before pause    %s"
				% [d.track.title, race_mode, location, race_time, last_speed, cause]
			)
		)
	was_active = not d.paused
	trigger = ""
	if not d.started or race_mode != mode(d):
		cause = ""
	var message := ""
	if (
		d.paused
		and not (d.choosing or d.views.editing or d.wheel_buttons.opened or d.controls.wizard)
	):
		if not d.started:
			message = display_note
		elif cause not in ["", "Finish", "Corner finished"]:
			message = "Paused    ·    " + cause
	if banner.text != message:
		banner.text = message
	banner.visible = not message.is_empty()
