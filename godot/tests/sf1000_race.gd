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
		return fixture("sf1000_race_fixture.py")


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


# The fixture is a separate process. Let its question arrive before
# injecting a contact so process scheduling cannot age the fake hit
# past the real 80 ms cutoff. Expiry is checked with explicit times.
func await_request():
	var pipe: FileAccess = dash.feedback.child.stdio
	var until := Time.get_ticks_msec() + 500
	while not pipe.get_length() and Time.get_ticks_msec() < until:
		await process_frame
	expect(pipe.get_length() > 0, "Fixture ready for a contact")


func links_idle():
	var until := Time.get_ticks_msec() + 3200
	while (dash.feedback or dash.state == Dashboard.State.CHECKING) and Time.get_ticks_msec() < until:
		await step()
	expect(not dash.feedback, "Helper did not end")
	expect(dash.locked or drive.controls.disconnected or dash.output is Dashboard.USB, "Display did not return")


func markers():
	await click("dashboard")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	expect(not dash.can_run(drive), "Keyboard cannot enable force")
	expect(dash.mode == "all" and not dash.feedback, "All effects selected, keyboard idle")
	await shot("feedback-unavailable")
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
		expect(dash.output.test_phase == phase, "Panel matches the last sample")
		expect(data == Dashboard.USB.test_sample(phase, phase), "Tyre check pipe record")
		expect(data.decode_u16(8) == [200, 700, 20, 20][phase], "Speed marker")
		expect(data.decode_u16(62) == [2000, 7000, 200, 200][phase], "Wear percentage")
		expect(data.decode_s32(64) == [80000, 105000, 93000, 105000][phase], "Temperature")
		if phase == 0:
			await shot("tyre-check")
		if phase == 2:
			await shot("tyre-98")
	dash.update(drive, start + Dashboard.USB.TEST_LENGTH_US)
	expect(not dash.testing and dash.output.frame == 0, "Timed check changed lap data")
	await click("tyre_check")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	expect(not dash.testing, "Test continued while unfocused")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	await click("tyre_check")
	await click("dash_done")
	expect(not dash.testing and drive.paused, "Closing the page stops the check")


func choose(mode: String):
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	await click("dashboard")
	expect(dash.can_run(drive), "Ready with a simulated B692")
	await click("force/" + mode)
	expect(dash.mode == mode and not dash.feedback and dash.output, "Choose directly in pause")
	await shot("feedback-" + mode)
	await click("dash_done")


func begin(mode: int, scenario: String):
	OS.set_environment("SF1000_RACE_CASE", scenario)
	await choose(Racing.MODES[mode])
	# The screenshot test window can lose focus while waiting for Metal.
	# Simulate the return to Drive immediately before the resume action.
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	drive.resume()
	expect(not drive.paused, "Could not resume")
	var crossed := false
	var until := Time.get_ticks_msec() + 2500
	while dash.feedback and dash.feedback.frame < 4 and Time.get_ticks_msec() < until:
		if dash.feedback.frame == 1 and mode in [Racing.Mode.ALL, Racing.Mode.COLLISION]:
			await await_request()
		if mode == Racing.Mode.ALL and dash.feedback.frame == 1 and not crossed:
			crossed = true
			# Cross between two live requests, after the helper has opened.
			# Use a real right-hand kerb on the selected circuit.
			var tyres = drive.car.tyres
			var entries: int = tyres.kerb_entries
			var station := 344 if drive.track.id == drive.Venues.MIAMI else 166
			var axis: Vector2 = drive.track.direction(station)
			var edge := 3.6
			if drive.track.id in [drive.Venues.BAKU, drive.Venues.MIAMI]:
				edge = drive.track.surface.edge(station, 1.) - .34
			for lateral in [0., edge, edge, 0.]:
				var point: Vector2 = drive.track.point(station) + Vector2(-axis.y, axis.x) * lateral
				tyres.sample(drive.track, station, point, axis, lateral)
			expect(tyres.kerb_entries == entries + 1 and not tyres.on_kerb, "One brief physical kerb")
		if mode == Racing.Mode.KERB:
			drive.car.tyres.on_kerb = true
		if (mode == Racing.Mode.COLLISION or scenario == "recover") and dash.feedback.frame == 1:
			dash.feedback.collision(drive, 4., Time.get_ticks_usec())
		await step()
		if dash.feedback and dash.feedback.activity == Racing.Activity.RECOVERING:
			expect(dash.feedback.hud_status(Time.get_ticks_usec()) == "FFB waiting", "Waiting during a gap")
			expect(not dash.feedback.impact_level and not dash.feedback.contact_until, "Drop outdated contacts")
	if scenario not in ["lost", "late", "slow"]:
		expect(dash.feedback and dash.feedback.frame >= 4 and not dash.output, "One active writer")
		if dash.feedback:
			expect(dash.feedback.effects > 0, "No moving requests")
			var peak: int = dash.feedback.peak_level
			expect(peak > 0 and peak <= dash.feedback.peak_limit(), "Profile strength")
			if mode == Racing.Mode.COLLISION:
				expect(peak == 1466 and dash.feedback.effects == 1, "One medium impact at 2x")
				expect(dash.feedback.hud_status(Time.get_ticks_usec()) == "FFB · Impact", "Live hit receipt")
			elif mode == Racing.Mode.SPRING:
				expect(dash.feedback.hud_status(Time.get_ticks_usec()) == "FFB · Spring", "Live spring receipt")
			await shot("feedback-driving")


func barrier(corner: bool):
	drive.change_mode("corner" if corner else "solo")
	var car = drive.car
	if corner:
		drive.practice.countdown = 0.
	# The old fixed station is in a 43 m run-off at Miami. Use the
	# rolling start on the approach to the timed lap for this impact.
	car.rolling_start(drive.practice.section.start if corner else drive.track.approach, 174.)
	await begin(Racing.Mode.ALL, "ok")
	var driver = dash.feedback
	await await_request()
	car.assist.steering = 0
	car.heading += .55
	for tick in 90:
		drive.advance(car.STEP, Vector3.UP, false)
		if drive.paused:
			break
	expect(drive.paused and car.crashed and car.impact_speed >= 8.5, "Street barrier crash")
	expect(driver.final_impact and dash.stopping, "Immediate pause retains the final hit")
	await links_idle()
	expect(driver.starts.w == 1 and driver.outcome == "stopped", "Exactly one crash pulse")
	expect(driver.peak_level == 1600, "2x hard hit accepted on crash")
	expect(not dash.stopping and dash.output, "Display restored after crash")
	if corner:
		expect(drive.practice.finished, "Corner completed on the crash step")
		drive.change_mode("solo")
	else:
		await click("dashboard")
		await shot("feedback-counts")
		await click("dash_done")


func session():
	fit_wheel()
	drive.change_mode("interactive")
	drive.action("distance/3")
	drive.resume()
	expect(dash.feedback and dash.feedback.mode == 3, "All effects on an ordinary start")
	expect(not Racing.rolling(drive), "Starting lights")
	for i in 1120:
		drive.advance(.05, Vector3(0., 1., 0.), true)
	var car = drive.car
	var sim = drive.interactive.sim
	expect(Racing.rolling(drive) and not drive.paused, "Player is moving")
	var tyre = sim.player.stint
	expect(tyre.wear > .009 and tyre.wear < .02 and tyre.remaining == 99, "Expected first-lap wear")
	# A held kerb is current when the helper comes online. A kerb
	# crossed and left during that delay must not play afterwards.
	for held in [false, true]:
		var starting := Racing.new()
		var original: bool = car.tyres.on_kerb
		car.tyres.on_kerb = true
		starting.surface(drive, 100)
		car.tyres.on_kerb = held
		starting.surface(drive, 600100)
		expect(starting.sample(drive, 600100).decode_u16(12) == (733 if held else 0), "Fresh kerb at startup")
		car.tyres.on_kerb = original
	var bridge := Racing.new()
	expect(bridge.hud_status(0) == "FFB starting", "Starting feedback")
	var record := bridge.sample(drive, Time.get_ticks_usec())
	expect(bridge.hud_status(0) == "FFB ready", "Sending a request alone cannot show active")
	expect(record[15] == (Racing.Flag.FIRM | Racing.Flag.MOVING), "Firm by default")
	for speed in [2.99, 3., 8.49, 8.5]:
		bridge.collision(drive, speed, 50)
		var level := bridge.sample(drive, 51).decode_u16(12)
		expect(level == (650 if speed < 3. else (733 if speed < 8.5 else 800)), "Firm hit at %s m/s" % speed)
	bridge.firm = false
	var standard := bridge.sample(drive, Time.get_ticks_usec())
	expect(record.decode_u16(8) >= standard.decode_u16(8)
		and record.decode_u16(10) > standard.decode_u16(10), "Firmer steering requests")
	bridge.collision(drive, 1., 100)
	expect(bridge.sample(drive, 101).decode_u16(12) == 500, "Light hit")
	expect(bridge.sample(drive, 102).decode_u16(12) == 0, "Single edge")
	bridge.collision(drive, 11., 103)
	bridge.collision(drive, .5, 104)
	expect(bridge.sample(drive, 105).decode_u16(12) == 800, "Strongest of two simultaneous hits")
	bridge.collision(drive, 12., 150)
	expect(bridge.sample(drive, 80150).decode_u16(12) == 0, "Expired impact")
	expect(record.decode_u16(78) == (100 - tyre.remaining) * 100, "Same whole percent as the HUD")
	var wear: float = tyre.wear
	for fraction in [0., .01999, .02, .02001, .023, .02999, .30, .70, .999, 1.]:
		tyre.wear = fraction
		var packet := bridge.sample(drive, 101000)
		expect(10000 - packet.decode_u16(78) == tyre.remaining * 100, "HUD match at %s" % fraction)
	tyre.wear = wear
	expect(record.decode_s32(80) == roundi(tyre.temperature * 1000.), "Live game temperature")
	var speed: float = car.speed
	car.speed = 7.99
	expect(not Racing.rolling(drive), "Walking speed")
	car.speed = speed
	sim.pit.locked = true
	expect(not Racing.rolling(drive), "Automatic pit approach")
	bridge.collision(drive, 12., 200)
	expect(bridge.sample(drive, 201).decode_u16(12) == 0, "No pit pulse")
	sim.pit.locked = false
	car.crashed = true
	expect(not Racing.rolling(drive), "Impact")
	car.crashed = false
	var phase: int = sim.control.phase
	sim.control.phase = sim.control.Phase.RED
	expect(not Racing.rolling(drive), "Red flag")
	sim.control.phase = phase
	await shot("tyres-driving")
	dash.output.track_lap(drive)
	dash.output.frame = 14
	dash.output.peak = 341.2 / 3.6
	dash.output.best = 87.123
	drive.pause()
	await choose("all")
	await click("dashboard")
	expect(dash.can_tune_rumble(drive), "Adjust Firm vibration while paused")
	expect(drive.controls.saved_index("kerb_strength", 3, 0) == 0, "Default 1x")
	await click("force/kerb/1")
	await click("force/collision/2")
	expect(drive.controls.saved_index("kerb_strength", 3, 0) == 1
		and drive.controls.saved_index("collision_strength", 3, 0) == 2, "Separate wheel settings")
	await shot("rumble-strength")
	await click("force/standard")
	expect(not dash.can_tune_rumble(drive), "Standard keeps the original levels")
	dash.choose_mode(drive, "kerb/2")
	expect(drive.controls.saved_index("kerb_strength", 3, 0) == 1, "Ignore hidden setting")
	await click("dash_done")
	await choose("spring")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	expect(not dash.feedback and dash.output, "Disarm before resume")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	await click("dashboard")
	await click("force/standard")
	expect(not dash.firm and dash.mode == "spring", "Strength keeps profile selected")
	await shot("feedback-standard")
	await click("dash_done")
	for mode in Racing.MODES.size():
		if mode == Racing.Mode.DAMPER:
			await click("dashboard")
			await click("force/spring")
			await click("force/firm")
			await click("dash_done")
		await begin(mode, "ok")
		if not dash.feedback:
			return
		expect(dash.feedback.firm == (mode != Racing.Mode.SPRING), "Use selected strength")
		expect(dash.feedback.kerb_strength == (1 if mode in [Racing.Mode.ALL, Racing.Mode.KERB] else 0)
			and dash.feedback.hit_strength == (2 if mode in [Racing.Mode.ALL, Racing.Mode.COLLISION] else 0),
			"Only scale the selected effects")
		if mode in [Racing.Mode.ALL, Racing.Mode.KERB]:
			expect(dash.feedback.peak_level == 1100, "1.5x kerb accepted")
		var sender = dash.feedback.display
		expect(not sender.worker.is_started() and sender.child.is_empty(), "Display pipe suspended")
		var recorded := FileAccess.get_file_as_bytes(feedback_file)
		if recorded.size() >= 96:
			var latest := recorded.slice(recorded.size() - 96)
			if mode == 3:
				var entry := recorded.slice(recorded.size() - 96 * (dash.feedback.frame - 1))
				expect(entry.decode_u16(8) > 0 and entry.decode_u16(10) > 0
					and entry.decode_u16(12) == 733, "Spring, damper and firm kerb requested together")
			expect(latest.decode_u32(40) == 87123 and latest.decode_u16(46) == 3412,
				"Timing history survived switching to feedback")
		else:
			expect(false, "No racing records")
		dash.connect_usb()
		dash.connect_rim("", "")
		expect(dash.running and not dash.stopping and not dash.output, "Block a second USB writer")
		var active = dash.feedback
		if mode == Racing.Mode.ALL:
			active.collision(drive, 4., Time.get_ticks_usec())
			expect(active.impact_level == 733, "Pending contact before pause")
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
		expect(not dash.locked and "Gaps 0" in dash.last_feedback, "Acknowledged stop")
		expect(sender.sent_life_bp == tyre.remaining * 100 and sender.sent_temp_milli == record.decode_s32(80),
			"Paused dashboard has the last display receipt")
		if mode == Racing.Mode.ALL:
			expect(active.impact_level == 0 and active.starts.w == 0, "Manual pause cancels queued impacts")
		if mode == Racing.Mode.COLLISION:
			expect("Collisions 1" in dash.last_feedback, "Confirmed impact count")
		expect(dash.mode == Racing.MODES[mode], "Preserve feedback choice on pause")
		drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
		expect(dash.output == sender and sender.worker.is_started(), "Display pipe restored")
		drive.resume()
		expect(dash.feedback and dash.feedback.mode == mode, "Resume restores feedback in one step")
		drive.pause()
		await choose("off")
		drive.resume()
		expect(not dash.feedback, "Display only after choosing Off")
		var resumed := await read_sample()
		expect(resumed.decode_u32(24) == 87123 and resumed.decode_u16(30) == 3412,
			"Timing history survived return to display only")
		drive.pause()
	await barrier(false)
	await barrier(true)
	drive.car.rolling_start(1550, 174.)
	drive.car.tyres.on_kerb = false
	await begin(Racing.Mode.ALL, "recover")
	var recovered = dash.feedback
	expect(recovered.activity == Racing.Activity.STEERING and not drive.paused, "Resume after a brief gap")
	drive.pause()
	await links_idle()
	expect(recovered.input_gaps == 1 and recovered.delayed_reports == 2 and not recovered.starts.w and "Gaps 1" in dash.last_feedback,
		"Recovery receipt excludes the missed contact")
	await begin(0, "late")
	await links_idle()
	expect(not drive.paused and "late" in dash.last_feedback, "Clean watchdog leaves display only")
	expect(dash.feedback_lost, "Racing HUD keeps the feedback drop visible")
	drive.pause()
	await begin(0, "ok")
	expect(not dash.feedback_lost, "Resume clears a previous drop")
	drive.controls.disconnected = true
	await step()
	await links_idle()
	expect(not dash.locked and dash.needs_attention, "Drop the disconnected USB handle")
	drive.controls.disconnected = false
	drive.pause()
	drive.resume()
	for i in 120:
		if dash.feedback and dash.feedback.frame >= 2:
			break
		await step()
	expect(dash.feedback and dash.feedback.frame >= 2, "Resume reconnects a returning B692")
	drive.pause()
	await links_idle()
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
	drive.action("start/settings")
	drive.action("start/controls")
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
