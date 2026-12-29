extends "sf1000_usb.gd"
## The normal menus, a synthetic controller, and two inert executables.
## Neither the native display nor the motor helper is ever launched here.
const Bindings = preload("res://drive/bindings.gd")
const Racing = Dashboard.Racing
var feedback_file := "user://race-usb-%d.bin" % OS.get_process_id()


class Simulated:
	extends Wired

	func _wheel_ready(d) -> bool:
		var c = d.controls
		return c.device == 11 and c.ready() and c.name == "Test TS-XW" and c.wheel

	func _race_path() -> String:
		return ProjectSettings.globalize_path("res://tests/sf1000_race_fixture.py")


func fit_wheel():
	var c = drive.controls
	c.select(11, true)
	c.name = "Test TS-XW"
	c.binding = Bindings.new(false, true)
	var b = c.binding
	b.steering = 0
	b.throttle = 1
	b.left = -.3
	b.right = .3
	b.full = 1.
	b.pedals.brake = 2
	b.pedals.pressed = 1.
	expect(b.valid() and c.ready() and c.wheel, "Synthetic wheel calibration")


func step():
	dash.update(drive, Time.get_ticks_usec())
	await process_frame


func links_idle():
	var until := Time.get_ticks_msec() + 3200
	while (dash.feedback or dash.state == Dashboard.State.CHECKING) and Time.get_ticks_msec() < until:
		await step()
	expect(not dash.feedback, "Helper did not end")
	expect(dash.locked or dash.output is Dashboard.USB, "Display did not return")


func markers():
	await click("dashboard")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	await click("race_force")
	expect(not dash.can_arm(drive), "Keyboard cannot enable force")
	drive.action("force_enable")
	expect(not dash.feedback and drive.dash_menu.choosing_force, "Rejected keyboard")
	await shot("feedback-unavailable")
	await click("force_back")
	await click("tyre_check")
	expect(dash.testing and drive.paused, "Tyre check only in pause")
	if not dash.testing:
		return
	var start: int = dash.output.test_start
	for phase in 4:
		var before := count()
		dash.update(drive, start + Dashboard.USB.TEST_STEP_US * phase)
		var until := Time.get_ticks_msec() + 2000
		while count() == before and Time.get_ticks_msec() < until:
			await process_frame
		expect(count() == before + 1, "Missing display check sample")
		if count() != before + 1:
			break
		var data := FileAccess.get_file_as_bytes(records).slice(before * RECORD)
		var worn := phase % 2 == 1
		expect(data == Dashboard.USB.test_sample(worn, phase), "Tyre check pipe record")
		expect(data.decode_u16(8) == (700 if worn else 200), "Speed marker")
		expect(data.decode_u16(62) == (7000 if worn else 2000), "Wear percentage")
		expect(data.decode_s32(64) == (105000 if worn else 80000), "Temperature")
		if phase == 0:
			await shot("tyre-check")
	dash.update(drive, start + Dashboard.USB.TEST_LENGTH_US)
	expect(not dash.testing and dash.output.frame == 0, "Timed check changed lap data")
	await click("tyre_check")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	expect(not dash.testing, "Test continued while unfocused")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	await click("tyre_check")
	await click("dash_done")
	expect(not dash.testing and drive.paused, "Closing the page stops the check")


func arm(mode: int):
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	await click("dashboard")
	await click("race_force")
	await click("force/%d" % mode)
	expect(dash.can_arm(drive), "Ready with a simulated B692")
	expect(not dash.feedback, "Selecting a profile started the helper")
	await shot("feedback-" + Racing.MODES[mode])
	await click("force_enable")
	expect(dash.feedback and dash.feedback.child.is_empty() and dash.output, "Nothing started in pause")
	drive.action("tyre_check")
	expect(not dash.testing, "Cannot insert a diagnostic into a race")
	await shot("feedback-armed")
	await click("dash_done")


func begin(mode: int, scenario: String):
	OS.set_environment("SF1000_RACE_CASE", scenario)
	await arm(mode)
	drive.resume()
	expect(not drive.paused, "Could not resume")
	var until := Time.get_ticks_msec() + 2500
	while dash.feedback and dash.feedback.frame < 4 and Time.get_ticks_msec() < until:
		if mode == 2:
			drive.car.tyres.on_kerb = true
		await step()
	if scenario not in ["lost", "late", "slow"]:
		expect(dash.feedback and dash.feedback.frame >= 4 and not dash.output, "One active writer")
		if dash.feedback:
			expect(dash.feedback.effects > 0, "No moving requests")
			var peak: int = dash.feedback.peak_level
			expect(peak > 0 and peak <= [800, 200, 333][mode], "Profile strength")
			await shot("feedback-driving")


func session():
	fit_wheel()
	drive.change_mode("interactive")
	drive.action("distance/3")
	drive.resume()
	expect(not Racing.rolling(drive), "Starting lights")
	for i in 1120:
		drive.advance(.05, Vector3(0., 1., 0.), true)
	var car = drive.car
	var sim = drive.interactive.sim
	expect(Racing.rolling(drive) and not drive.paused, "Player is moving")
	await shot("tyres-driving")
	var tyre = sim.player.stint
	expect(tyre.wear > .009 and tyre.wear < .02 and tyre.remaining == 99, "Expected first-lap wear")
	var bridge := Racing.new()
	var record := bridge.sample(drive, Time.get_ticks_usec())
	expect(record.decode_u16(74) == roundi(tyre.wear * 10000.), "Live game wear")
	expect(record.decode_s32(76) == roundi(tyre.temperature * 1000.), "Live game temperature")
	var speed: float = car.speed
	car.speed = 7.99
	expect(not Racing.rolling(drive), "Walking speed")
	car.speed = speed
	sim.pit.locked = true
	expect(not Racing.rolling(drive), "Automatic pit approach")
	sim.pit.locked = false
	car.crashed = true
	expect(not Racing.rolling(drive), "Impact")
	car.crashed = false
	var phase: int = sim.control.phase
	sim.control.phase = sim.control.Phase.RED
	expect(not Racing.rolling(drive), "Red flag")
	sim.control.phase = phase
	dash.output.track_lap(drive)
	dash.output.frame = 14
	dash.output.peak = 341.2 / 3.6
	dash.output.best = 87.123
	drive.pause()
	await arm(0)
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	expect(not dash.feedback and dash.output, "Disarm before resume")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	for mode in 3:
		await begin(mode, "ok")
		var sender = dash.feedback.display
		expect(not sender.worker.is_started() and sender.child.is_empty(), "Display pipe suspended")
		var recorded := FileAccess.get_file_as_bytes(feedback_file)
		if recorded.size() >= 92:
			var latest := recorded.slice(recorded.size() - 92)
			expect(latest.decode_u32(36) == 87123 and latest.decode_u16(42) == 3412,
				"Timing history survived switching to feedback")
		else:
			expect(false, "No racing records")
		dash.connect_usb()
		dash.connect_rim("", "")
		expect(dash.running and not dash.stopping and not dash.output, "Block a second USB writer")
		if mode == 0:
			key(KEY_SPACE)
		elif mode == 1:
			drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
		else:
			drive.pause("", "Finish")
		expect(drive.paused and dash.stopping, "Pause signals stop")
		drive.action("tour")
		expect(app.drive == drive, "Cannot leave while awaiting a confirmed stop")
		drive.resume()
		expect(drive.paused, "Wait for stop before resume")
		await links_idle()
		expect(not dash.locked and "off" in dash.last_feedback, "Acknowledged stop")
		drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
		expect(dash.output == sender and sender.worker.is_started(), "Display pipe restored")
		drive.resume()
		var resumed := await read_sample()
		expect(resumed.decode_u32(24) == 87123 and resumed.decode_u16(30) == 3412,
			"Timing history survived return to display only")
		drive.pause()
	drive.car.tyres.on_kerb = false
	await begin(0, "late")
	await links_idle()
	expect(not drive.paused and "late" in dash.last_feedback, "Clean watchdog leaves display only")
	expect(Time.get_ticks_msec() < dash.feedback_alert_until, "Racing HUD warns when feedback drops")
	drive.pause()
	await begin(0, "ok")
	drive.controls.disconnected = true
	await step()
	await links_idle()
	expect(not dash.locked, "Normal stop on loss of wheel selection")
	drive.controls.disconnected = false
	drive.pause()
	await begin(0, "unsafe")
	drive.pause()
	await links_idle()
	expect(dash.locked and drive.paused and not dash.output, "Unconfirmed stop must lock")
	dash.connect_usb()
	dash.connect_rim(RIM_IP, MAC)
	expect(dash.locked and not dash.output and not dash.wanted, "No automatic restart after a fault")
	await shot("feedback-locked")
	await click("dash_done")
	drive.resume()
	expect(drive.paused, "Safety lock prevents a restart")
	for scenario in ["lost", "slow"]:
		dash = Simulated.new()
		drive.dashboard = dash
		dash.setup(prefs, false, true)
		await begin(0, scenario)
		await links_idle()
		expect(dash.locked and drive.paused and not dash.output, "No stop receipt: " + scenario)
		drive.dash_menu.close()


func run():
	var args := OS.get_cmdline_user_args()
	if "--sf1000-usb" in args or "--sf1000" in args or "--wheel" in args:
		quit(1)
		return
	OS.set_environment("SF1000_TEST_RECORDS", ProjectSettings.globalize_path(records))
	OS.set_environment("SF1000_RACE_RECORDS", ProjectSettings.globalize_path(feedback_file))
	OS.unset_environment("SF1000_TEST_UNPLUG")
	app = load("res://main.tscn").instantiate()
	app.preferences = prefs
	root.add_child(app)
	app.set_process(false)
	drive = app.drive
	drive.sound.muted = true
	drive.controls.select(-1)
	dash = Simulated.new()
	drive.dashboard = dash
	dash.setup(prefs, false, true)
	for i in 6:
		await process_frame
	await markers()
	await session()
	app.queue_free()
	await process_frame
	for file in [records, feedback_file, prefs, prefs.get_basename() + "-pauses.log", prefs.get_basename() + "-drive.cfg"]:
		if FileAccess.file_exists(file):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	print("Racing USB · ", checks, " checks · ", failed, " failures")
	quit(int(failed > 0))
