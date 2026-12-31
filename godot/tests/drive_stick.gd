extends SceneTree
## Inject ordinary Godot joypad events for an isolated test device. macOS
## device discovery and the horizontal axis still need a physical check.
const ID := 11
const FPS := 60
const STEP := 1. / FPS
const IDLE := .662745
const FULL := -1.
const MID := -.035102
var viewer
var drive
var controls
var failures := 0
var checks := 0
var frames := 0
var capture_dir := OS.get_environment("F1_GP_CAPTURE")
var movie := false


func check(ok: bool, why: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(why)


func _initialize():
	run.call_deferred()


func axis(index: JoyAxis, amount: float):
	var event := InputEventJoypadMotion.new()
	event.axis = index
	event.axis_value = amount
	event.device = ID
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func button(index: JoyButton, down: bool):
	var event := InputEventJoypadButton.new()
	event.button_index = index
	event.pressed = down
	event.device = ID
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func lever(value: float):
	axis(JOY_AXIS_RIGHT_Y, value)


func twist(value: float):
	axis(JOY_AXIS_RIGHT_X, value)


func brake(down: bool):
	button(JOY_BUTTON_START, down)


func step(count := 1):
	for i in count:
		drive.update(STEP)


func snapshot(label: String):
	if not capture_dir or movie:
		return
	drive.panel.queue_redraw()
	await RenderingServer.frame_post_draw
	check(
		root.get_texture().get_image().save_png(capture_dir.path_join(label + ".png")) == OK,
		"Save " + label
	)


func frame():
	if not movie:
		return
	viewer.scenery.present(drive.car.running_time)
	drive.panel.queue_redraw()
	frames += 1
	await process_frame


func run():
	movie = "--film" in OS.get_cmdline_user_args()
	var film_corners := "--film-corners" in OS.get_cmdline_user_args()
	if ID in Input.get_connected_joypads() or JOY_BUTTON_START != 6 or JOY_AXIS_RIGHT_Y != 3:
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	# Start the baseline at Rettifilo even when the default tour is Monaco.
	viewer.open_drive(viewer.Venues.MONZA)
	drive = viewer.drive
	drive.action("start/solo")
	controls = drive.controls
	controls.select(-1)
	# Feed the exact Mac profile using an unused pad ID. No OS device is
	# created. Every reading below goes through Controls.poll and Bindings.
	controls.device = ID
	controls.identity = "stick-test"
	controls.name = "Thrustmaster T.A320 Copilot"
	controls.copilot = true
	controls.load_binding()
	if not movie and not film_corners:
		await process_frame
		await check_device()
	await compare_laps()
	if not movie:
		movie = film_corners
		await check_practice()
	if not movie:
		check_corner_stop()
		await check_interactive()
		await _check_pit_controls()
		await _check_race_control()
		await _check_weather()
		await _check_circuits()
		await check_unplug()
	check(not viewer.race.api.active and viewer.race.api.generation == 0, "Network used")
	# The unplug check stops both streams in a burst of simulated ticks.
	# Let the real audio mixer relinquish them before terminating the test.
	var motor: WeakRef = weakref(drive.sound.motor.stream)
	var air: WeakRef = weakref(drive.sound.air.stream)
	drive.action("tour")
	viewer.queue_free()
	await process_frame
	if not movie:
		var deadline := Time.get_ticks_msec() + 1000
		while (motor.get_ref() or air.get_ref()) and Time.get_ticks_msec() < deadline:
			await process_frame
		check(not motor.get_ref() and not air.get_ref(), "Audio streams retained after Drive")
	print(
		"Copilot test input • ",
		checks,
		" checks • ",
		failures,
		" failures • ",
		frames,
		" film frames"
	)
	quit(int(failures > 0))


func check_device():
	check(
		(
			controls.binding.steering == 2
			and controls.binding.throttle == 3
			and controls.binding.brake == 6
		),
		"Preset"
	)
	step()
	drive.action("pause")
	check(drive.paused, "Zero sample accepted as idle")
	lever(IDLE)
	twist(.0039)
	step()
	check(controls.neutral(), "Measured idle")
	await snapshot("stick")
	drive.action("side")
	axis(JOY_AXIS_LEFT_X, .89)
	twist(-1.)
	lever(FULL)
	step()
	check(controls.value.x > .8 and controls.value.y == 1., "Check A0 and A3")
	await snapshot("stick-side")
	axis(JOY_AXIS_LEFT_X, 0.)
	drive.action("twist")
	step()
	check(controls.value == Vector3(-1., 1., 0.), "Twist not restored")
	brake(true)
	step()
	check(controls.lever_demand == 1. and controls.value == Vector3(-1., 0., 1.), "B6 with twist")
	await snapshot("stick-test-brake")
	twist(0.)
	brake(false)
	drive.action("pause")
	check(drive.paused, "Launched at full throttle")
	lever(IDLE)
	step()
	drive.action("pause")
	check(not drive.paused, "Neutral start")
	lever(FULL)
	step(210)
	check(drive.car.speed > 34. and drive.car.throttle == 1., "In-game full throttle")
	brake(true)
	step()
	check(drive.car.throttle == 0. and drive.car.brake > 0., "B6 did not cut power")
	step(32)
	lever(MID)
	step(3)
	brake(false)
	step(55)
	check(drive.car.throttle > .4 and drive.car.throttle < .45, "Wrong throttle remembered")
	brake(true)
	lever(IDLE)
	step(8)
	brake(false)
	step(75)
	check(drive.car.throttle == 0., "Idle should cancel return")
	lever(FULL)
	step(30)
	button(JOY_BUTTON_PADDLE1, true)
	step()
	check(controls.reversing and drive.car.throttle == 0., "Reverse switch did not cut power")
	lever(.749192)
	button(JOY_BUTTON_PADDLE1, false)
	step()
	check(controls.neutral() and not controls.reversing, "Idle after reverse")
	drive.action("pause")
	check(drive.paused, "Pause before time trial")


func compare_laps():
	twist(0.)
	lever(IDLE)
	step()
	drive.action("trial")
	var trial = drive.trial
	drive.sound.muted = true
	drive.action("pause")
	lever(FULL)
	for i in 7200:
		step()
		if drive.paused:
			break
	lever(IDLE)
	step()
	check(trial.finished and trial.personal_best and trial.valid, "Default full-lever time trial")
	if not trial.finished:
		return
	print("Guided baseline via A3 • %.3f s" % drive.car.lap.last_time)
	drive.sound.muted = false
	drive.action("restart")
	check(trial.best.duration > 0 and not drive.started and drive.paused, "No target after restart")
	if movie:
		drive.panel.draw.connect(test_label)
		for i in 3 * FPS:
			await frame()
	await snapshot("stick-trial")
	drive.action("pause")
	lever(FULL)
	var car = drive.car
	var phases := {}
	var failed := false
	var current := 0
	var efforts := [
		[0., 0.],
		[3., 0.],
		[4.7, -.66],
		[7., -.66],
		[8., 0.],
		[16., 0.],
		[18., -.48],
		[22., -.48],
		[23., 0.],
		[35., 0.],
		[36., .49],
		[38., .49],
		[40., 0.],
		[60., 0.],
		[63., -.64],
		[65., -.64],
		[67., 0.],
		[83., 0.],
		[84.5, .48],
		[87., .48],
		[89., 0.],
		[180., 0.],
	]
	for i in 7200:
		var t: float = car.lap.elapsed
		if t >= 1.1 and not phases.has("brake"):
			brake(true)
			phases.brake = true
		if t >= 1.5 and not phases.has("release"):
			brake(false)
			phases.release = true
		if t >= efforts[current + 1][0]:
			current += 1
		var a: Array = efforts[current]
		var b: Array = efforts[current + 1]
		twist(lerpf(a[1], b[1], smoothstep(a[0], b[0], t)))
		drive.onboard = (t >= 22. and t < 40.) or (t >= 58. and t < 78.)
		step()
		if drive.paused:
			break
		if phases.has("brake") and not phases.has("release"):
			failed = failed or car.throttle > 0. or car.brake <= 0. or controls.lever_demand != 1.
			if not phases.has("cut") and car.brake >= .95:
				phases.cut = true
				await snapshot("stick-cut")
		if (
			phases.has("release")
			and not phases.has("return")
			and car.returning_power
			and car.throttle > .4
		):
			phases["return"] = true
			await snapshot("stick-return")
		if t >= 4. and t < 6. and car.lateral < -1.:
			phases.line = true
		if (
			t >= 7.
			and t < 12.
			and car.brake > .4
			and car.assist.brake_request > .4
			and car.throttle == 0.
			and not phases.has("auto")
		):
			phases.auto = true
			await snapshot("stick-corner")
		if t >= 35. and t < 39. and drive.onboard:
			phases.onboard = true
		if trial.ghost.visible:
			phases.ghost = true
		await frame()
	check(not failed and phases.has("cut") and phases.has("return"), "Brake and return sequence")
	check(
		phases.has("line") and phases.has("auto") and phases.has("onboard"),
		"Assisted line, corner braking or camera"
	)
	check(
		trial.finished and trial.valid and phases.has("ghost"),
		"Failed Copilot retry " + drive.reason
	)
	print("Test brake, power return and steering • %.3f s • " % car.lap.last_time, phases)
	if movie:
		for i in 4 * FPS:
			await frame()
	await snapshot("stick-result")


func test_label():
	var panel = drive.panel
	var rect := Rect2(panel.size.x * .5 - 119., panel.size.y - 57., 238., 34.)
	panel.box(rect, panel.DARK, 8)
	panel.caption(rect, "AUTOMATED JOYSTICK INPUT", 13)


func tap(key: Key):
	for down in [true, false]:
		var event := InputEventKey.new()
		event.keycode = key
		event.physical_keycode = key
		event.pressed = down
		Input.parse_input_event(event)
		Input.flush_buffered_events()


func click(key: String):
	if not capture_dir or movie:
		drive.action(key)
		return
	drive.panel.queue_redraw()
	await RenderingServer.frame_post_draw
	check(drive.panel.buttons.has(key), "Missing button " + key)
	if drive.panel.buttons.has(key):
		for down in [true, false]:
			var event := InputEventMouseButton.new()
			# Inject window pixels, including the viewport's stretch scale.
			event.position = (
				drive.panel.get_viewport_transform() * drive.panel.buttons[key].get_center()
			)
			event.button_index = MOUSE_BUTTON_LEFT
			event.pressed = down
			Input.parse_input_event(event)
			Input.flush_buffered_events()


func check_practice():
	# From a real flying-lap result, select a corner for offline practice.
	if movie:
		drive.panel.draw.connect(test_label)
		for i in 2 * FPS:
			await frame()
	tap(KEY_TAB)
	check(drive.choosing and drive.trial.finished, "Time trial review")
	var original: int = drive.selected_corner
	tap(KEY_DOWN)
	check(drive.selected_corner == (original + 1) % 7, "Select another corner")
	tap(KEY_UP)
	check(drive.selected_corner == original, "Return to the suggested corner")
	await snapshot("stick-review")
	while drive.selected_corner > 0:
		tap(KEY_UP)
	for i in 3 * FPS:
		await frame()
	var ghost = drive.trial.ghost
	await click("practise")
	check(not drive.trial and not drive.car.trace and not is_instance_valid(ghost), "Leaked ghost")
	var p = drive.practice
	check(p and p.index == 0 and not drive.started and drive.paused, "Rettifilo setup")
	lever(IDLE)
	twist(0.)
	step()
	await click("braking_help/0")
	await snapshot("stick-practice")
	for i in 2 * FPS:
		await frame()
	tap(KEY_ENTER)
	await attempt(p, 15, "practice")
	for i in 2 * FPS:
		await frame()
	var first: int = p.time_ms
	var point: float = p.first_brake
	tap(KEY_C)
	tap(KEY_R)
	await attempt(p, 18, "retry")
	check(p.previous_ms == first and p.time_ms < first, "Missing previous time on improvement")
	check(p.previous.first_brake == point and p.first_brake < point, "No change in braking point")
	check(drive.corner_records[p.key].time_ms == p.time_ms, "Did not keep the faster time")
	for i in 4 * FPS:
		await frame()
	if movie:
		return
	tap(KEY_C)
	var best: int = p.time_ms
	tap(KEY_R)
	check(not drive.paused and p.countdown == 3. and p.previous_ms == best, "Instant retry")
	lever(FULL)
	step(60)
	var remaining: float = p.countdown
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	step(120)
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	check(drive.paused and p.countdown == remaining, "Focus loss did not freeze countdown")
	drive.action("braking_help/2")
	check(controls.braking_help == 0, "Aids changed during the countdown")
	await snapshot("stick-practice-paused")
	tap(KEY_R)
	check(drive.paused and not drive.started and p.countdown == 3., "Restarted on hot lever")
	lever(IDLE)
	step()
	await click("braking_help/2")
	tap(KEY_ENTER)
	check(not p.previous_ms and not drive.paused, "Manual and automatic records mixed")
	lever(FULL)
	step(1200)
	check(p.finished and p.automatic and p.improved and drive.paused, "Automatic retry")
	await snapshot("stick-practice-auto")
	await click("choose")
	check(drive.choosing and drive.selected_corner == 0, "Cannot choose next section")
	await snapshot("stick-picker")
	await click("corner/5")
	check(drive.practice.index == 5 and drive.paused and not drive.started, "Choose Ascari")
	lever(IDLE)
	step()
	tap(KEY_P)
	tap(KEY_ESCAPE)
	check(not drive.choosing and drive.practice.index == 5, "Escape from picker")
	await click("solo")
	check(not drive.practice and not drive.car.trace and not drive.started, "Leave practice")
	tap(KEY_P)
	tap(KEY_UP)
	tap(KEY_ENTER)
	check(drive.practice.index == 4 and drive.paused, "Keyboard section picker")
	drive.action("solo")


func attempt(p, reaction_frames: int, prefix: String):
	lever(FULL)
	check(not drive.paused and p.countdown == 3., "Rolling start in neutral")
	var queue := []
	queue.resize(reaction_frames)
	queue.fill(false)
	var pressing := false
	var presses := 0
	var cut := true
	var returning := false
	var stages := {}
	var saw_finish := false
	for i in 24 * FPS:
		var cue = drive.cue
		var stage: String = cue.Stage.keys()[cue.stage]
		if not stages.has(stage) and p.countdown == 0.:
			stages[stage] = true
			await snapshot(prefix + "-corner-" + stage.to_lower())
		if not saw_finish and drive.car.station > 971.:
			saw_finish = not p.includes_turn(cue.turn)
			check(saw_finish, "Exit still points towards the next bend")
			check(is_finite(p.gap_ms) == bool(p.previous_ms), "Inconsistent live comparison")
			await snapshot(prefix + "-exit")
		queue.append(stage == "BRAKE" or stage == "HOLD")
		var down: bool = queue.pop_front()
		if down != pressing:
			brake(down)
			pressing = down
			presses += int(down)
		step()
		if pressing:
			cut = cut and drive.car.throttle == 0. and controls.lever_demand == 1.
		if drive.car.returning_power and drive.car.throttle > 0.:
			returning = true
		if drive.paused:
			break
		await frame()
	check(cut and returning and presses == 2, "B6 cut and return through both turns")
	check(stages.has_all(["PREPARE", "BRAKE", "HOLD", "RELEASE"]), "Missing a brake cue")
	check(
		saw_finish and p.finished and p.improved and p.entry_kmh > 0 and p.exit_kmh > 0,
		"Missing score"
	)
	if p.previous_ms:
		check(p.gap_ms == p.time_ms - p.previous_ms, "Lost time through exit")
	check(not p.automatic and p.first_brake > 100. and p.first_brake < 140., "Brake point")
	print(
		(
			"Rettifilo • %d ms, first brake %.1f m before T1, %s"
			% [p.time_ms, p.first_brake, stages.keys()]
		)
	)
	await snapshot(prefix + "-hot")
	lever(IDLE)
	brake(false)
	step()
	await snapshot(prefix + "-result")


func check_corner_stop():
	# Take over from Early at the first chicane. The A3 lever stays fully
	# advanced through a complete stop and a second press during power return.
	drive.action("solo")
	lever(IDLE)
	twist(0.)
	step()
	drive.action("pause")
	lever(FULL)
	var car = drive.car
	for i in 25 * FPS:
		step()
		if car.assist.brake_request > .5:
			break
	check(car.brake > 0. and car.throttle == 0., "No automatic brake at Rettifilo")
	brake(true)
	var cut := true
	for i in 6 * FPS:
		step()
		cut = cut and car.throttle == 0. and car.brake > 0. and controls.lever_demand == 1.
	check(cut and car.manual_brake and car.speed == 0., "Full lever fought a complete stop")
	var position: Vector2 = car.position
	step(30)
	check(not drive.paused and car.position == position, "Creep or pause with B6 held")
	brake(false)
	step(24)
	check(car.returning_power and car.speed > 0. and car.throttle < .6, "No rollout on release")
	brake(true)
	step()
	check(car.manual_brake and car.throttle == 0., "Second B6 press failed to cut power")
	step(24)
	brake(false)
	for i in 15 * FPS:
		step()
		if car.station > 1100. or drive.paused:
			break
	check(car.station > 1100. and car.lap.valid and not drive.paused, "Failed to leave chicane")
	drive.action("pause")


func check_interactive():
	# A held rear button must leave the three measured axes/buttons usable
	# together, including the power cut and return in a busy field.
	lever(IDLE)
	twist(.0039)
	step()
	var profile: Dictionary = controls.binding.save()
	await click("single_race")
	await click("start/distance")
	await click("start/pick/0")
	await click("start/grid")
	if drive.menu.page == "confirm":
		await click("start/end")
	var race = drive.interactive
	check(race and race.models.size() == 19, "No local grid with stick")
	await click("views")
	await click("bind")
	brake(true)
	brake(false)
	check(drive.views.binding and drive.views.rear_button() < 0, "Camera took brake")
	button(JOY_BUTTON_Y, true)
	button(JOY_BUTTON_Y, false)
	check(drive.views.rear_button() == JOY_BUTTON_Y, "Could not assign rear button")
	tap(KEY_V)
	step()
	await click("pause")
	step(330)
	check(not drive.paused and not race.waiting(), "Lights with physical input profile")
	lever(FULL)
	step(155)
	button(JOY_BUTTON_Y, true)
	twist(.5)
	step(3)
	check(drive.views.rear and controls.value.x > 0. and drive.car.throttle == 1., "Rear + power")
	brake(true)
	step(2)
	check(drive.views.rear and controls.lever_demand == 1., "Lost lever or rear view")
	check(drive.car.throttle == 0. and drive.car.brake > 0., "B6 with rear and twist")
	await snapshot("stick-interactive-rear")
	twist(0.)
	brake(false)
	step(8)
	check(drive.car.returning_power and drive.car.throttle > 0., "No return with rear held")
	button(JOY_BUTTON_Y, false)
	step(36)
	check(not drive.views.rear and drive.car.throttle == 1., "Release did not restore the view")
	var now: int = race.sim.tick
	tap(KEY_V)
	step(12)
	check(drive.paused and drive.views.editing and race.sim.tick == now, "Field moved")
	tap(KEY_V)
	tap(KEY_ENTER)
	check(drive.paused and race.sim.tick == now, "Race resumed at full throttle")
	lever(IDLE)
	step()
	tap(KEY_ENTER)
	step()
	check(not drive.paused and race.sim.tick > now, "Neutral resume failed")
	check(controls.binding.save() == profile, "Camera binding modified calibration")
	tap(KEY_SPACE)
	check(drive.paused, "Pause after stick race")


func _check_pit_controls():
	var race = drive.interactive
	var profile: Dictionary = controls.binding.save()
	await click("restart")
	await click("distance/10")
	await click("pit_button")
	for reserved in [JOY_BUTTON_START, JOY_BUTTON_PADDLE1, JOY_BUTTON_Y]:
		button(reserved, true)
		button(reserved, false)
		check(
			race.buttons.binding == "pit_button" and controls.auxiliary("pit_button") == -1,
			"Bound reserved button"
		)
	await snapshot("stick-reserved")
	button(JOY_BUTTON_A, true)
	button(JOY_BUTTON_A, false)
	check(controls.auxiliary("pit_button") == JOY_BUTTON_A, "Pit request not assigned")
	await click("tyre_button")
	button(JOY_BUTTON_A, true)
	button(JOY_BUTTON_A, false)
	check(race.buttons.binding == "tyre_button", "Duplicate binding")
	button(JOY_BUTTON_B, true)
	button(JOY_BUTTON_B, false)
	await snapshot("stick-pits")
	await click("views")
	await click("bind")
	button(JOY_BUTTON_B, true)
	button(JOY_BUTTON_B, false)
	check(
		drive.views.binding and drive.views.rear_button() == JOY_BUTTON_Y,
		"Rear overwrote strategy button"
	)
	tap(KEY_ESCAPE)
	tap(KEY_V)
	step()
	tap(KEY_ENTER)
	step(331)
	lever(FULL)
	twist(.5)
	brake(true)
	button(JOY_BUTTON_A, true)
	button(JOY_BUTTON_B, true)
	step(7)
	var pit = race.sim.pit
	check(pit.requested == 1 and pit.next_tyre == "SOFT", "Held pit buttons repeated or ignored")
	check(
		controls.value.x > 0. and drive.car.manual_brake and not drive.car.throttle,
		"Pit actions interrupted B6"
	)
	brake(false)
	button(JOY_BUTTON_A, false)
	button(JOY_BUTTON_B, false)
	button(JOY_BUTTON_A, true)
	button(JOY_BUTTON_A, false)
	check(not pit.requested, "Could not cancel with stick")
	twist(0.)
	step(60)
	check(drive.car.throttle > 0. and not drive.views.rear, "Lever lost after request")
	tap(KEY_SPACE)
	await click("pit_button")
	tap(KEY_DELETE)
	check(
		controls.auxiliary("pit_button") == -1 and controls.binding.save() == profile,
		"Clearing pit button changed calibration"
	)


func _check_race_control():
	var race = drive.interactive
	var profile: Dictionary = controls.binding.save()
	lever(IDLE)
	step()
	await click("restart")
	await click("rules/2")
	await click("drill/3")
	await click("plan/4")
	await snapshot("stick-flags")
	check(race.sim.rules == 2 and race.sim.pit.requested == 4, "Rules with a joystick")
	tap(KEY_ENTER)
	step(326)
	lever(FULL)
	step(60 * 25)
	check(race.sim.control.suspended and drive.car.speed == 0., "Lever defeated suspension")
	var frozen: int = race.sim.tick
	brake(true)
	step(145)
	check(race.sim.tick == frozen, "Controller advanced the red clock")
	step(240)
	check(race.sim.control.convoy and drive.car.manual_brake, "B6 lost on restart")
	check(drive.car.speed == 0. and not drive.car.throttle, "Powered through held brake")
	await snapshot("stick-restart")
	brake(false)
	step(60)
	check(drive.car.speed > 0. and race.sim.player.protected, "No controlled power return")
	check(
		race.sim.pit.requested == 4 and profile == controls.binding.save(), "Lost plan or binding"
	)
	tap(KEY_SPACE)


func _check_weather():
	var race = drive.interactive
	var profile: Dictionary = controls.binding.save()
	lever(IDLE)
	step()
	await click("restart")
	await click("drill/0")
	await click("weather/2")
	await click("start_set/MEDIUM")
	await click("advice_button")
	for reserved in [JOY_BUTTON_START, JOY_BUTTON_PADDLE1, JOY_BUTTON_Y, JOY_BUTTON_B]:
		button(reserved, true)
		button(reserved, false)
		check(race.buttons.binding == "advice_button", "Engineer took a reserved button")
	button(JOY_BUTTON_X, true)
	button(JOY_BUTTON_X, false)
	check(controls.auxiliary("advice_button") == JOY_BUTTON_X, "Engineer binding")
	await snapshot("stick-weather")
	tap(KEY_ENTER)
	step(326)
	lever(FULL)
	step(170)
	var pit = race.sim.pit
	check(race.sim.advice() == "INTERMEDIATE" and not pit.requested, "Engineer booked a stop")
	for expected in ["WET", "SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET"]:
		button(JOY_BUTTON_B, true)
		button(JOY_BUTTON_B, false)
		check(pit.next_tyre == expected, "Rain tyre cycle " + expected)
	brake(true)
	button(JOY_BUTTON_X, true)
	step(9)
	check(pit.requested == 1 and pit.next_tyre == "INTERMEDIATE", "Engineer button")
	check(drive.car.manual_brake and not drive.car.throttle, "Booking overrode the brake")
	button(JOY_BUTTON_X, false)
	await snapshot("stick-call")
	brake(false)
	step(45)
	check(drive.car.throttle > 0., "Power did not return in the rain")
	tap(KEY_SPACE)
	await click("advice_button")
	tap(KEY_DELETE)
	check(controls.auxiliary("advice_button") == -1, "Could not clear engineer")
	check(profile == controls.binding.save(), "Engineer changed throttle calibration")


func _check_circuits():
	# Keep using the measured Copilot profile across all three circuits.
	# A full lever carried across must not start a new drive.
	var saved: Dictionary = controls.binding.save()
	drive.action("solo")
	lever(FULL)
	step()
	tap(KEY_BRACKETRIGHT)
	drive = viewer.drive
	await process_frame
	step()
	check(drive.track.id == drive.Venues.MONACO and drive.controls == controls, "Copilot in Monaco")
	check(controls.binding.save() == saved and controls.device == ID, "Lost lever calibration")
	tap(KEY_ENTER)
	check(drive.paused and not drive.started, "Held lever started a new circuit")
	lever(IDLE)
	step()
	await snapshot("stick-monaco")
	tap(KEY_ENTER)
	lever(FULL)
	step(100)
	twist(.30)
	step(6)
	check(controls.value.x > 0. and drive.car.throttle > .9, "Monaco twist and power")
	tap(KEY_BRACKETLEFT)
	check(viewer.drive == drive and not drive.paused, "Changed circuit while moving")
	brake(true)
	step(6)
	check(drive.car.manual_brake and not drive.car.throttle, "No Monaco brake priority")
	await snapshot("monaco-b6")
	lever(MID)
	twist(0.)
	brake(false)
	step(65)
	check(
		drive.car.throttle > .2 and drive.car.throttle < .7,
		"Monaco restored a stale throttle setting"
	)
	tap(KEY_SPACE)
	tap(KEY_BRACKETLEFT)
	check(viewer.drive == drive and drive.pending_circuit == drive.Venues.MONZA, "Lost active run")
	tap(KEY_BRACKETLEFT)
	drive = viewer.drive
	await process_frame
	check(drive.track.id == drive.Venues.MONZA and drive.controls == controls, "Copilot in Monza")
	check(controls.binding.save() == saved and drive.paused, "New track or profile mismatch")
	# Traverse the street circuits, then wrap to Monza with the same binding.
	var streets: Array = drive.Catalog.entries.keys().slice(2)
	streets.reverse()
	for circuit in streets:
		tap(KEY_BRACKETLEFT)
		drive = viewer.drive
		await process_frame
		step()
		check(drive.track.id == circuit and drive.controls == controls, "Street circuit")
		check(controls.binding.save() == saved and drive.paused, "Lost throttle profile")
		lever(IDLE)
		step()
		tap(KEY_ENTER)
		lever(FULL)
		step(100)
		check(not drive.paused and drive.car.throttle > .9, "No street acceleration")
		brake(true)
		step(6)
		check(drive.car.manual_brake and not drive.car.throttle, "No street brake priority")
		await snapshot(drive.Venues.RACES[circuit].slug + "-b6")
		brake(false)
		step(65)
		check(drive.car.throttle > .9 and not drive.car.manual_brake, "Power did not return")
		tap(KEY_SPACE)
		# Confirm the circuit change before the next iteration.
		tap(KEY_BRACKETRIGHT if circuit == streets.back() else KEY_BRACKETLEFT)
	streets.reverse()
	for circuit in streets.slice(1):
		tap(KEY_BRACKETRIGHT)
		drive = viewer.drive
		await process_frame
		check(drive.track.id == circuit and drive.paused, "Return to street circuit")
	tap(KEY_BRACKETRIGHT)
	drive = viewer.drive
	await process_frame
	check(drive.track.id == drive.Venues.MONZA and drive.paused, "Failed circuit wrap")


func check_unplug():
	drive.action("solo")
	lever(IDLE)
	twist(0.)
	step()
	drive.action("pause")
	lever(FULL)
	step(120)
	brake(true)
	step(10)
	brake(false)
	step(24)
	check(drive.car.throttle > 0. and drive.car.returning_power, "No active return at unplug")
	drive._connection_changed(ID, false)
	var elapsed: float = drive.car.running_time
	step(90)
	check(drive.paused and controls.disconnected and controls.value == Vector3.ZERO, "Unplug pause")
	check(
		(
			drive.car.throttle == 0.
			and not drive.car.returning_power
			and drive.car.running_time == elapsed
		),
		"Power resumed after unplug"
	)
	await snapshot("stick-unplugged")
	drive.action("device")
	check(controls.keyboard and drive.paused, "Unsafe keyboard fallback")
