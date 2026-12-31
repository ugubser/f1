extends SceneTree
## Full viewer, local mode and native keyboard events. With an optional
## capture directory after --, also check the HUD using a real renderer.
var viewer
var failures := 0
var captures := ""


func check(ok: bool, why: String):
	if not ok:
		push_error(why)
		failures += 1


func _initialize():
	run.call_deferred()


func command(code: Key, shift := false):
	var event := InputEventKey.new()
	event.keycode = code
	event.shift_pressed = shift
	event.pressed = true
	viewer._unhandled_input(event)


func hold(code: Key, down: bool):
	var event := InputEventKey.new()
	event.keycode = code
	event.physical_keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func tick(frames: int):
	for i in frames:
		viewer._process(1. / 60.)


func capture(label: String):
	if not captures:
		return
	await RenderingServer.frame_post_draw
	var filename := captures.path_join(label + ".png")
	check(root.get_texture().get_image().save_png(filename) == OK, "Cannot save " + label)


func click(panel: Control, key: String):
	if not panel.buttons.has(key):
		check(false, "Missing button " + key)
		return
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = true
	event.position = panel.get_viewport_transform() * panel.buttons[key].get_center()
	Input.parse_input_event(event)
	Input.flush_buffered_events()
	event = event.duplicate()
	event.pressed = false
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func check_contact_audio(d):
	var car = d.car
	var road = d.sound.road
	# Keep the player on the road and use the real contact model on a
	# separate car to check the change from kerb to gravel at Lesmo.
	var probe = preload("res://drive/car.gd").new(d.track)
	probe.spawn(2510)
	var axis: Vector2 = d.track.direction(2510)
	probe.speed = 31.
	for offset in [d.track.widths[2510], -d.track.widths[2510] - 4.8]:
		var spot: Vector2 = probe.position + Vector2(-axis.y, axis.x) * offset
		probe.tyres.sample(d.track, probe.station, spot, axis, offset)
		d.sound.mix_state(probe, .05)
		check(
			road.playing and road.stream == (road.kerb if offset > 0. else road.stones),
			"Surface audio"
		)
	probe.spawn(2510)
	probe.speed = 50.
	probe.tyres.forces(50., .02, 0., 1., .05)
	d.sound.mix_state(probe, .05)
	check(road.playing and road.stream == road.scrub, "Understeer feedback")
	d.sound.silence()
	check(not road.playing and not d.sound.motor.playing, "Road sound after pause")
	road.hit_wall()
	check(
		road.playing and road.stream == road.impact and road.stream.loop_mode == 0, "Impact sound"
	)
	d.action("mute")
	d.sound.mix_state(probe, .05)
	check(not road.playing and not d.sound.air.playing and car.speed == 0., "Muting contact")
	d.action("mute")


func run():
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		captures = args[0]
		if DisplayServer.get_name() == "headless":
			push_error("Screenshots require a rendering driver.")
			quit(1)
			return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	await process_frame
	if captures:
		await capture("tour")
		click(viewer.hud, "drive")
	else:
		command(KEY_F3)
	await process_frame
	var d = viewer.drive
	if not d:
		push_error("Drive did not open")
		quit(1)
		return
	check(d.menu.page == "home", "Drive start page")
	if captures:
		await capture("start")
		click(d.panel, "start/solo")
	else:
		for i in d.menu.actions.size():
			if d.menu.focus == "solo":
				break
			command(KEY_DOWN)
		check(d.menu.focus == "solo", "Practice unreachable from Start")
		command(KEY_ENTER)
	await process_frame
	check(not d.menu.opened and not d.event_race, "Practice did not open")
	# A tour opens its own playable circuit. Switch using the same controls
	# as the player, then run the established Monza steering / audio tests.
	if viewer.race.circuit == 9523:
		check(d.track.id == 9523 and d.track.length == 3277, "Lost Monaco on entry")
		var old_car: MeshInstance3D = d.model
		var old_controls = d.controls
		if captures:
			await capture("monaco-setup")
			click(d.panel, "circuit/9590")
		else:
			command(KEY_BRACKETLEFT)
		await process_frame
		d = viewer.drive
		check(
			d.controls == old_controls and not is_instance_valid(old_car),
			"Leaked old car or lost binding"
		)
	var api = viewer.race.api
	check(d.paused and not d.started and not api.active, "Drive should start in offline setup")
	check(not viewer.hud.visible and d.panel.visible, "Overlapping Tour controls")
	check(not viewer.hud.button_down, "Hidden Tour retained a mouse press")
	viewer.act("race")
	check(not api.active and viewer.drive == d, "Drive received a hidden Race action")
	check(viewer.race.circuit == 9590 and d.model.visible, "Monza Ferrari missing")
	check(viewer.race.models.is_empty() and api.view_path.is_empty(), "Unexpected replay view")
	d.controls.select(-1)
	d._connection_changed(9, true)
	check(d.controls.keyboard and d.controls.ready(), "A hotplug took over Keyboard")
	d.panel.queue_redraw()
	await capture("setup")
	check_contact_audio(d)
	check(d.controls.steering_help == 2 and d.controls.braking_help == 2, "Default driver aids")
	# Deliberately overshoot Rettifilo later to exercise manual recovery.
	if captures:
		click(d.panel, "steering_help/0")
		click(d.panel, "braking_help/0")
	else:
		d.action("steering_help/0")
		d.action("braking_help/0")
	check(not d.controls.steering_help and not d.controls.braking_help, "Manual settings")
	var player: MeshInstance3D = d.model
	var initial := player.transform
	var wheel: MeshInstance3D = player.get_node("FrontL/FrontL")
	var origin: float = wheel.material_override.get_shader_parameter("spin")
	tick(10)
	check(player.transform == initial and d.car.running_time == 0., "Simulation advanced in setup")
	if captures:
		click(d.panel, "pause")
	else:
		command(KEY_ENTER)
	check(not d.paused and d.started, "Cannot start from neutral")
	hold(KEY_W, true)
	tick(710)
	check(d.car.speed > 80. and d.car.gear == 8, "Keyboard did not accelerate")
	check(d.car.lap.number == 1 and d.car.lap.valid, "Crossing did not start timing")
	check(d.model.position.distance_to(initial.origin) > 500., "Car failed to move")
	check(wheel.material_override.get_shader_parameter("spin") != origin, "Static wheel")
	check(d.sound.motor.playing and d.sound.motor.pitch_scale > 1., "Missing engine feedback")
	check(not viewer.playing and not viewer.touring and not viewer.free, "Drive keys moved tour")
	await capture("chase")
	command(KEY_M)
	check(d.sound.muted and not d.sound.motor.playing, "Mute")
	command(KEY_M)
	var chase := viewer.camera.transform as Transform3D
	command(KEY_C)
	check(
		d.onboard and viewer.camera.position.distance_to(player.position) < 1.6, "Onboard mounting"
	)
	check(chase.origin.distance_to(player.position) > 8., "Chase mounting")
	for i in 140:
		if d.car.braking_distance(62.) > 866. - d.car.station:
			break
		tick(1)
	check(d.car.station > 673. and d.car.station < 735., "First braking prompt outside approach")
	await capture("onboard")
	command(KEY_H)
	check(d.clean, "Clean view")
	command(KEY_H)
	var frozen: float = d.car.running_time
	d._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	tick(12)
	check(d.paused and d.car.throttle == 0. and d.car.running_time == frozen, "Focus loss")
	check(not d.sound.motor.playing and not d.sound.air.playing, "Audio while paused")
	d._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	var pause_reason: String = d.reason
	command(KEY_SPACE)
	check(d.paused, "Resumed with accelerator held")
	hold(KEY_W, false)
	tick(1)
	check(d.controls.neutral() and d.reason == pause_reason, "Stale prompt at idle")
	command(KEY_SPACE)
	check(not d.paused, "Neutral resume")
	hold(KEY_W, true)
	tick(200)
	check(d.paused and d.car.stopped and not d.car.lap.valid, "Off-course recovery")
	command(KEY_ENTER)
	check(d.paused and d.car.stopped, "Recovered at full throttle")
	hold(KEY_W, false)
	tick(1)
	await capture("recovery")
	command(KEY_ENTER)
	check(not d.paused and d.car.speed == 0. and not d.car.lap.valid, "Recovery")
	command(KEY_R)
	check(not d.paused and d.car.speed == 0., "Manual recovery")
	command(KEY_R, true)
	check(d.car.lap.number == 0 and d.car.running_time == 0., "New run")
	hold(KEY_D, true)
	hold(KEY_W, true)
	tick(28)
	check(player.get_node("FrontR").rotation.y < -.2 and d.car.steer > .8, "Twist animation")
	hold(KEY_D, false)
	hold(KEY_S, true)
	tick(22)
	check(d.car.throttle == 0. and d.car.brake == 1., "Simultaneous throttle and brake")
	hold(KEY_W, false)
	hold(KEY_S, false)
	command(KEY_ESCAPE)
	check(d.paused and api.generation == 0, "Unexpected request during practice")
	command(KEY_ESCAPE)
	await process_frame
	check(
		not viewer.drive and not is_instance_valid(player) and viewer.hud.visible,
		"Player leaked to Tour"
	)
	check(viewer.camera.transform == viewer.presets[viewer.preset].pose, "Lost tour camera")
	command(KEY_SPACE)
	tick(10)
	check(viewer.playing and viewer.touring, "Tour playback broken")
	command(KEY_F3)
	check(viewer.drive and not viewer.playing and not api.active, "Tour intruded into Drive")
	viewer.drive.action("tour")
	viewer.queue_free()
	await process_frame
	print("Drive session checks finished, failures = ", failures)
	quit(int(failures > 0))
