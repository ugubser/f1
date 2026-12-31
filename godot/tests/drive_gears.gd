extends "drive_wheel.gd"
## Real setup, input events, switching circuits and disk-backed ghosts. Reuse
## the wheel fixture so calibration and hotplug exercise the same input path.
const Box = preload("res://drive/gearbox.gd")
const Controls = preload("res://drive/controls.gd")
const DOWN := 4
const UP := 5
var prefs := "user://g53-gears-%d.cfg" % Time.get_ticks_usec()
var bests := {}


func run():
	if ID in Input.get_connected_joypads() or (ID - 1) in Input.get_connected_joypads():
		quit(1)
		return
	await start_game()
	if not drive or drive.track.id != drive.Venues.MONACO:
		push_error("Run with -- --drive monaco")
		quit(1)
		return
	c.select(-1)
	await click("gearbox")
	await click("transmission/2")
	await shot("gears-keyboard")
	key(KEY_ESCAPE)
	key(KEY_ENTER)
	key(KEY_X)
	check(drive.car.gear == 2 and c.transmission == Box.Mode.MANUAL, "Keyboard up")
	frames(6)
	key(KEY_Z)
	check(drive.car.gear == 1, "Keyboard down")
	key(KEY_SPACE)
	drive.action("gearbox")
	drive.action("transmission/0")
	drive.action("wheel_done")
	await stick_test()
	c.select(ID, true)
	c.name = "Thrustmaster TS-XW Racer"
	idle()
	frames()
	await learn()
	if c.ready():
		await bind()
		await paddle_test()
		await timed_modes()
		await laps()
		for id in drive.Catalog.entries:
			if id == drive.Venues.MONACO:
				continue  # Covered by the initial run before changing circuits.
			await click("circuit/%d" % id)
			drive = viewer.drive
			await process_frame
			frames()
			check(drive.track.id == id and c == drive.controls, "Circuit switch")
			await laps()
		await restart_game()
		var args := OS.get_cmdline_user_args()
		for id in drive.Catalog.entries:
			if "--" + drive.Venues.RACES[id].slug not in args:
				continue
			viewer.open_drive(id)
			drive = viewer.drive
			await process_frame
			check(drive.controls == c and c.ready(), "Wheel lost after return")
		await interactive_test()
	check(not viewer.race.api.active and viewer.race.api.generation == 0, "Network used")
	viewer.queue_free()
	await process_frame
	var folder := DirAccess.open("user://")
	for name in folder.get_files():
		if name.begins_with(prefs.get_file().get_basename()):
			folder.remove(name)
	print("Drive gears · %d checks · %d failures" % [checks, failures])
	quit(int(failures > 0))


func start_game():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = prefs
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	drive = viewer.drive
	await click("start/settings")
	await click("start/controls")
	c = drive.controls
	await process_frame


func stick_test():
	c.select(ID - 1)
	c.name = "Thrustmaster T.A320 Copilot"
	c.identity = "stick-test"
	c.copilot = true
	c.load_binding()
	axis(3, .665, ID - 1)
	frames()
	check(c.ready() and c.neutral(), "Copilot idle")
	await click("gearbox")
	await click("transmission/1")
	await click("up_button")
	for reserved in [6, 16]:
		tap(reserved, ID - 1)
		check(c.auxiliary("up_button") == -1 and drive.wheel_buttons.note, "Reserved control")
	tap(UP, ID - 1)
	await click("down_button")
	tap(DOWN, ID - 1)
	await shot("gears-stick")
	await click("wheel_done")
	key(KEY_ENTER)
	tap(UP, ID - 1)
	check(drive.car.gear == 2 and not drive.paused, "Copilot shift")
	press(6, true, ID - 1)
	frames(12)
	check(drive.car.brake > .9 and not drive.car.throttle, "Copilot brake after assignment")
	press(6, false, ID - 1)
	key(KEY_SPACE)


func paddle_test():
	var b: Box = drive.car.gearbox
	await click("gearbox")
	check(c.transmission == Box.Mode.AUTOMATIC, "New wheel profile default")
	check(c.auxiliary("up_button") == -1, "Stick buttons appeared on wheel")
	await click("down_button")
	tap(DOWN, ID - 1)
	check(c.auxiliary("down_button") == -1, "Wrong device")
	tap(12)
	check(not drive.wheel_buttons.note.is_empty(), "Pause assigned as paddle")
	tap(DOWN)
	await click("up_button")
	tap(DOWN)
	check(c.auxiliary("up_button") == -1 and drive.wheel_buttons.note, "Duplicate paddle")
	tap(UP)
	await click("wheel_done")
	tap(12)
	tap(UP)
	check(not drive.paused and b.gear == 1 and not b.notice, "Automatic ignored paddle")
	tap(12)
	check(drive.paused and drive.history.cause == "Wheel pause button", "Wheel pause source")
	await click("wheel_buttons")
	await click("transmission/1")
	press(UP, true)
	await shot("gears-assisted")
	press(UP, false)
	await click("transmission/2")
	await click("wheel_done")
	await shot("gears-setup")
	tap(UP)
	tap(12)
	check(b.gear == 1 and b.mode == Box.Mode.MANUAL, "Launch shift")
	tap(UP, ID - 1)
	check(b.gear == 1, "Other wheel shifted")
	press(UP, true)
	frames(9)
	press(UP, true)
	check(b.gear == 2, "Held paddle repeated")
	press(UP, false)
	tap(DOWN)
	tap(UP)
	check(b.gear == 1, "Shift cut bypassed")
	axis(THROTTLE, -1.)
	frames(220)
	check(b.gear == 1 and b.lights() == 100, "Reached manual limiter")
	await shot("gears-limit")
	tap(UP)
	frames(30)
	tap(DOWN)
	check(b.rejected and b.gear == 2, "Over-rev permitted")
	await shot("gears-protection")
	axis(BRAKE, .9)
	frames(25)
	check(b.gear == 2 and drive.car.speed * 3.6 < 105., "Held rejected downshift")
	tap(DOWN)
	check(b.gear == 1 and not b.rejected, "Fresh safe downshift")
	idle()
	frames(8)
	tap(UP)
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	frames(10)
	tap(DOWN)
	check(drive.paused and b.gear == 2, "Shift out of focus")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	drive._connection_changed(ID, false)
	drive._connection_changed(ID, true)
	idle()
	frames()
	check(c.transmission == Box.Mode.MANUAL and c.auxiliary("up_button") == UP, "Reconnect")
	var saved := Controls.new(prefs)
	saved.select(ID, true)
	check(saved.ready(), "Lost saved wheel")
	if saved.ready():
		check_profile(saved.binding.save(), c.binding.save())
	check(saved.transmission == 2 and saved.auxiliary("down_button") == DOWN, "Lost paddles")
	saved.choose_profile("twist")
	check(saved.transmission == 0 and saved.auxiliary("down_button") < 0, "Wheel leaked to stick")
	saved.choose_profile("wheel")
	check(saved.transmission == 2 and saved.auxiliary("up_button") == UP, "Lost wheel profile")


func check_profile(saved: Dictionary, expected: Dictionary):
	# ConfigFile writes decimal values for 32-bit axis samples.
	for key in expected:
		if expected[key] is Dictionary:
			check_profile(saved[key], expected[key])
		elif expected[key] is float:
			check(absf(saved[key] - expected[key]) < .000001, "Calibration " + str(key))
		else:
			check(saved[key] == expected[key], "Binding " + str(key))


func timed_modes():
	drive.action("trial")
	var id: String = drive.trial.key
	check(id.ends_with("-manual"), "Missing manual group")
	tap(12)
	var gear: int = drive.car.gear
	tap(DOWN)
	frames(5)
	check(drive.car.gear == gear and drive.trial.countdown > 0., "Shift during countdown")
	tap(12)
	await click("gearbox")
	await shot("gears-locked")
	drive.action("transmission/0")
	key(KEY_ESCAPE)
	c.select(-1)
	check(c.transmission == 2 and c.preferred_transmission == 0, "Device change bypassed lock")
	key(KEY_ENTER)
	check(
		not drive.paused and drive.trial.key == id and drive.trial.matching_settings, "Locked run"
	)
	key(KEY_SPACE)
	drive.action("restart")
	check(c.transmission == 0 and not drive.trial.key.ends_with("-manual"), "Lock survived restart")
	c.select(ID, true)
	c.name = "Thrustmaster TS-XW Racer"
	idle()
	frames()
	drive.action("solo")
	drive.action("choose")
	drive.action("corner/0")
	check(drive.practice != null, "Corner practice")
	key(KEY_ENTER)
	gear = drive.car.gear
	tap(DOWN)
	check(drive.practice.key.ends_with("-manual") and drive.car.gear == gear, "Practice lock")
	key(KEY_SPACE)
	drive.action("solo")


func laps():
	for mode in [Box.Mode.AUTOMATIC, Box.Mode.ASSISTED, Box.Mode.MANUAL]:
		drive.action("trial")
		drive.action("transmission/%d" % mode)
		var trial = drive.trial
		var b: Box = drive.car.gearbox
		var group: String = trial.key
		check(not bests.has(group) and not trial.best.duration, "Ghost shared between groups")
		if mode == Box.Mode.AUTOMATIC:
			check(group.ends_with("-v2-s2-b2-p1"), "Changed automatic key")
		tap(12)
		axis(THROTTLE, -1.)
		var up := 0
		var down := 0
		for i in 10500:
			if trial.countdown <= 0. and mode != Box.Mode.AUTOMATIC:
				if b.suggested() > b.gear:
					tap(UP)
					up += 1
				elif mode == Box.Mode.MANUAL and b.suggested() > 0:
					tap(DOWN)
					down += 1
			frames()
			if drive.paused:
				break
		check(trial.finished and trial.valid and trial.saved, "Save lap " + group)
		check(mode == 0 or up >= 3, "No paddle upshifts " + group)
		check(mode != 2 or down >= 3, "No paddle downshifts " + group)
		check(up + down < 150, "Oscillating shift cues " + group)
		bests[group] = trial.best.duration
		print(group, " · ", trial.best.duration, " ms · ", up, " up · ", down, " down")
		idle()
		frames()
		drive.action("solo")


func restart_game():
	viewer.queue_free()
	await process_frame
	await start_game()
	c.select(ID, true)
	idle()
	frames()
	check(c.transmission == Box.Mode.MANUAL and c.ready(), "Saved transmission")
	for circuit in drive.Catalog.entries:
		if drive.track.id != circuit:
			viewer.open_drive(circuit)
			drive = viewer.drive
			await process_frame
		drive.action("trial")
		for mode in 3:
			drive.action("transmission/%d" % mode)
			var trial = drive.trial
			check(
				trial.best.duration > 0 and bests.get(trial.key) == trial.best.duration,
				"Ghost " + trial.key
			)
		drive.action("solo")
	check(
		bests.size() == drive.Catalog.entries.size() * 3 and drive.history.recent.size() == 3,
		"Lost records"
	)
	# The default interactive test starts in Monza.
	viewer.open_drive(drive.Venues.MONZA)
	drive = viewer.drive
	await process_frame


func interactive_test():
	drive.action("interactive")
	drive.action("distance/10")
	tap(12)
	tap(UP)
	check(drive.interactive.waiting() and drive.car.gear == 1, "Shift under start lights")
	frames(335)
	axis(THROTTLE, -1.)
	frames(115)
	tap(UP)
	check(drive.car.gear == 2 and not drive.paused, "Interactive paddle")
	frames(20)
	tap(7)
	var pit = drive.interactive.sim.pit
	check(pit.requested > 0, "Pit request interfered with paddles")
	var b: Box = drive.car.gearbox
	var lane_checked := false
	var shifted_after_exit := false
	var full := "--race" in OS.get_cmdline_user_args()
	for i in 32000 if full else 5800:
		if pit.in_lane:
			if pit.driver.stopped and not lane_checked:
				check(b.guided and b.gear == 1 and not b.suggested(), "Guided service")
				tap(UP)
				check(b.gear == 1, "Shift in guided lane")
				lane_checked = true
				await shot("gears-service")
		elif b.suggested():
			var gear := b.gear
			tap(UP if b.suggested() > gear else DOWN)
			if lane_checked and b.gear != gear:
				shifted_after_exit = true
		drive.update(.05)
		if drive.paused or (shifted_after_exit and not full):
			break
	check(lane_checked and pit.driver.visits == 1 and not pit.in_lane, "Pit service")
	check(shifted_after_exit and b.mode == Box.Mode.MANUAL, "Manual control after merge")
	if full:
		check(drive.interactive.finished and pit.driver.row.laps == 10, "Ten-lap manual race")
		print("Interactive manual · ", pit.driver.row.laps, " laps · ", pit.driver.visits, " stop")
	else:
		tap(12)
		check(drive.paused and drive.history.cause == "Wheel pause button", "Interactive pause")
