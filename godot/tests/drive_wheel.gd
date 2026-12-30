extends SceneTree
## Exercise actual Drive setup, the calibrated inputs and the car through
## an unused Godot device ID. No physical wheel or macOS driver is involved.
const ID := 11
const STEER := 0
const THROTTLE := 5
const BRAKE := 6
const CLUTCH := 1
const STEP := 1. / 60.
var viewer
var drive
var c
var checks := 0
var failures := 0
var capture := OS.get_environment("F1_GP_CAPTURE")


func check(ok: bool, why: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(why)


func _initialize():
	run.call_deferred()


func send(event: InputEvent):
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func axis(index: JoyAxis, value: float, device := ID):
	var event := InputEventJoypadMotion.new()
	event.device = device
	event.axis = index
	event.axis_value = value
	send(event)


func press(index: JoyButton, down: bool, device := ID):
	var event := InputEventJoypadButton.new()
	event.device = device
	event.button_index = index
	event.pressed = down
	send(event)


func tap(index: JoyButton, device := ID):
	press(index, true, device)
	press(index, false, device)


func key(code: Key):
	for down in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.pressed = down
		send(event)


func frames(count := 1):
	for _i in count:
		drive.update(STEP)


func click(action: String):
	if not capture:
		drive.action(action)
		return
	drive.panel.queue_redraw()
	await RenderingServer.frame_post_draw
	check(drive.panel.buttons.has(action), "Missing button " + action)
	if not drive.panel.buttons.has(action):
		return
	var rect: Rect2 = drive.panel.buttons[action]
	check(drive.panel.hit_test(rect.get_center()) == action, "Covered button " + action)
	var point: Vector2 = drive.panel.get_viewport_transform() * rect.get_center()
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.position = point
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = down
		send(event)


func shot(name: String):
	if capture:
		drive.panel.queue_redraw()
		await RenderingServer.frame_post_draw
		check(root.get_texture().get_image().save_png(capture.path_join(name + ".png")) == OK, name)


func idle():
	axis(STEER, .01)
	axis(THROTTLE, 1.)
	axis(BRAKE, -.9)
	axis(CLUTCH, .98)


func sweep(index: JoyAxis, amount: float):
	axis(index, amount)
	frames(12)
	idle()
	frames(18)


func learn():
	await click("calibrate")
	press(24, true)
	for pedal in [THROTTLE, BRAKE, CLUTCH]:
		sweep(pedal, 1. if pedal == BRAKE else -1.)
	frames(35)
	await shot("wheel-centre")
	await click("confirm")
	# Reversed steering and asymmetric stops. The base needn't hit full lock.
	axis(STEER, .39)
	frames(20)
	await shot("wheel-left")
	idle()
	frames(18)
	sweep(STEER, -.34)
	sweep(THROTTLE, -1.)
	await shot("wheel-brake")
	sweep(BRAKE, .9)
	await shot("wheel-clutch")
	sweep(CLUTCH, -1.)
	press(24, false)
	check(not c.wizard and c.ready(), "Calibration with rotary held")
	if not c.ready():
		return
	check(c.binding.pedals.brake == BRAKE and c.binding.pedals.clutch == CLUTCH, "Pedal order")
	check(c.binding.steering == STEER and c.binding.throttle == THROTTLE, "Wheel and accelerator")
	var saved: Dictionary = c.binding.save()
	await click("calibrate")
	frames(45)
	key(KEY_ENTER)
	sweep(STEER, .39)
	key(KEY_ESCAPE)
	check(c.ready() and c.binding.save() == saved, "Cancel changed live profile")
	await click("twist")
	check(not c.wheel and not c.ready(), "Should not auto-calibrate a stick")
	await click("wheel")
	check(c.ready() and c.binding.save() == saved, "Wheel profile no longer available")
	axis(STEER, .025)
	frames()
	check(not is_zero_approx(c.value.x) and c.neutral(), "Steering alone leaves pedals neutral")
	await click("recentre")
	check(c.neutral() and is_equal_approx(c.binding.centre, .025), "Recentre button")
	idle()
	await click("recentre")
	check(c.neutral() and c.binding.save() == saved, "Restored wheel centre")
	frames()
	await shot("wheel-ready")


func bind():
	await click("wheel_buttons")
	check(drive.wheel_buttons.opened, "Button sheet closed")
	await click("pause_button")
	tap(12, ID - 1)
	check(c.auxiliary("pause_button") == -1, "Other device assigned")
	tap(12)
	await click("camera_button")
	tap(12)
	check(c.auxiliary("camera_button") == -1 and drive.wheel_buttons.note, "Duplicate button")
	await shot("wheel-conflict")
	tap(13)
	for entry in [["rear_button", 1], ["pit_button", 7], ["tyre_button", 8], ["advice_button", 15]]:
		await click(entry[0])
		tap(entry[1])
		check(c.auxiliary(entry[0]) == entry[1], "Missing " + entry[0])
	press(1, true)
	await shot("wheel-buttons")
	press(1, false)
	tap(12)
	check(drive.paused and drive.wheel_buttons.opened, "Assignment started car")
	await click("camera_button")
	await click("wheel_clear")
	check(c.auxiliary("camera_button") == -1, "Clear failed")
	await click("camera_button")
	tap(13)
	await click("wheel_done")
	check(not drive.wheel_buttons.opened and c.neutral(), "Leave button sheet")


func check_drive():
	axis(STEER, -.34)
	axis(THROTTLE, -1.)
	axis(BRAKE, 0.)
	frames()
	await shot("wheel-overlap")
	check(c.value.is_equal_approx(Vector3(1., 0., .5)) and c.lever_demand == 1., "Both pedals")
	tap(12)
	check(drive.paused and not drive.started, "Hot start")
	idle()
	axis(CLUTCH, -1.)
	frames()
	key(KEY_ENTER)
	check(drive.paused, "Clutch held at launch")
	idle()
	axis(THROTTLE, -1., ID - 1)
	tap(12, ID - 1)
	frames()
	check(c.neutral() and drive.paused, "Other controller drove car")
	tap(12)
	check(not drive.paused, "Neutral start")
	var camera: bool = drive.onboard
	tap(13)
	check(drive.onboard != camera, "Change camera")
	axis(THROTTLE, -1.)
	frames(85)
	check(drive.car.throttle > .98 and drive.car.speed > 10., "Car did not accelerate")
	press(1, true)
	axis(BRAKE, 0.)
	frames(8)
	check(drive.views.rear and drive.car.manual_brake, "Rear look while braking")
	check(absf(drive.car.brake - .5) < .01 and drive.car.throttle == 0., "Proportional braking")
	await shot("wheel-on-track")
	press(1, false)
	axis(THROTTLE, 0.)
	axis(BRAKE, -.9)
	frames(10)
	check(drive.car.returning_power and drive.car.throttle < .25, "No smooth power return")
	frames(35)
	check(absf(drive.car.throttle - .5) < .01 and not drive.views.rear, "Lost new throttle demand")
	axis(CLUTCH, -1.)
	frames(8)
	check(drive.car.throttle == 0. and drive.car.brake == 0., "Clutch should coast")
	axis(CLUTCH, .98)
	frames(18)
	tap(12)
	check(drive.paused and not drive.car.throttle, "Wheel pause did not clear power")
	tap(12)
	check(drive.paused, "Hot resume")
	idle()
	axis(STEER, .14)
	frames()
	tap(12)
	check(not drive.paused and absf(c.value.x) > .1, "Resume holding steering through a corner")
	idle()
	axis(THROTTLE, -1.)
	frames(15)
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	tap(12)
	check(drive.paused and not drive.car.throttle, "Focus loss")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	idle()
	frames()


func lap():
	drive.action("trial")
	key(KEY_ENTER)
	axis(THROTTLE, -1.)
	for i in 9500:
		frames()
		if drive.paused:
			break
	check(drive.trial.finished and drive.trial.valid, "Guided lap " + drive.track.title)
	print("Wheel  ·  ", drive.track.title, "  ·  %.3f s" % drive.car.lap.last_time)
	idle()
	frames()
	drive.action("solo")


func race():
	drive.action("interactive")
	drive.action("distance/10")
	drive.action("weather/2")
	drive.action("start_set/MEDIUM")
	frames()
	tap(12)
	frames(335)
	check(not drive.paused and not drive.interactive.waiting(), "Lights never cleared")
	axis(THROTTLE, -1.)
	var sim = drive.interactive.sim
	var pit = sim.pit
	for i in 240:
		frames()
		if sim.advice():
			break
	check(sim.advice() == "INTERMEDIATE", "No tyre advice yet")
	var rubber: String = pit.next_tyre
	tap(7)
	check(pit.requested > 0, "Pit toggle did not book a stop")
	tap(8)
	check(pit.next_tyre != rubber, "Cycle tyre")
	tap(7)
	check(not pit.requested, "Cancel stop before engineer choice")
	tap(15)
	axis(BRAKE, .45)
	frames(9)
	check(pit.requested > 0 and pit.next_tyre == "INTERMEDIATE", "SF1000 pit or advice mapping")
	check(drive.car.throttle == 0. and drive.car.brake > .7, "Rain brake priority")
	axis(BRAKE, -.9)
	frames(25)
	check(drive.car.throttle > 0., "No power after release")
	drive._connection_changed(ID, false)
	var time: float = drive.car.running_time
	frames(24)
	check(drive.paused and c.disconnected and not c.ready(), "Disconnect while moving")
	check(
		c.value == Vector3.ZERO and not drive.car.throttle and drive.car.running_time == time,
		"Unplug did not clear power"
	)
	await shot("wheel-disconnected")
	drive._connection_changed(ID, true)
	frames()
	check(c.wheel and c.ready() and c.auxiliary("pause_button") == 12, "Replug lost controls")
	tap(12)
	check(drive.paused, "Reconnected with open throttle")
	idle()
	frames()
	tap(12)
	check(not drive.paused, "Reconnect and neutral")
	tap(12)
	# A genuine zero after movement must still show a pedal reading.
	axis(THROTTLE, 0.)
	frames()
	check(not c.awaiting_pedal(THROTTLE, c.binding.idle), "Zero after sampled movement")
	drive._connection_changed(ID, false)
	axis(BRAKE, 0.)
	axis(CLUTCH, 0.)
	drive._connection_changed(ID, true)
	frames()
	check(c.awaiting_pedal(THROTTLE, c.binding.idle), "Missing throttle sample")
	check(c.awaiting_pedal(BRAKE, c.binding.pedals.released), "Missing brake sample")
	check(c.awaiting_pedal(CLUTCH, c.binding.pedals.engaged), "Missing clutch sample")
	check(
		not c.awaiting_pedal(BRAKE, 0.) and not c.awaiting_pedal(-1, 1.), "Shared or absent pedal"
	)
	tap(12)
	check(drive.paused and not c.neutral(), "Assumed idle before pedals reported")
	await shot("wheel-awaiting-pedals")
	idle()
	frames()
	check(c.neutral() and not c.awaiting_pedal(THROTTLE, c.binding.idle), "Pedals at rest")
	drive._connection_changed(ID, false)
	await click("device")
	check(c.keyboard and drive.paused, "Keyboard fallback")


func run():
	if ID in Input.get_connected_joypads() or (ID - 1) in Input.get_connected_joypads():
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	drive = viewer.drive
	if (
		not drive
		or (
			drive.track.id
			not in [
				drive.Venues.MONACO, drive.Venues.SINGAPORE, drive.Venues.VEGAS, drive.Venues.BAKU
			]
		)
	):
		push_error("Run with --drive Monaco, Singapore, Vegas or Baku and --wheel")
		quit(1)
		return
	if "--sf1000" in OS.get_cmdline_user_args():
		check(drive.dash_menu.opened and not drive.dashboard.output, "Unpaired wheel sent data")
		await click("dash_done")
		check(not drive.dash_menu.opened, "Cannot continue with USB only")
	c = drive.controls
	if Input.get_connected_joypads().is_empty():
		check(c.keyboard and c.waiting_for_wheel, "Wait for wheel at startup")
		await shot("wheel-waiting")
	c.select(ID, true)
	c.name = "Thrustmaster TS-XW Racer"
	idle()
	frames()
	check(c.wheel and not c.ready(), "Guessed axis order")
	await shot("wheel-new")
	await learn()
	if c.ready():
		await bind()
		await check_drive()
		lap()
		await click("circuit/9590")
		drive = viewer.drive
		await process_frame
		frames()
		check(
			drive.controls == c and c.wheel and drive.track.id == drive.Venues.MONZA,
			"Changing circuits"
		)
		lap()
		await race()
	check(not viewer.race.api.active and viewer.race.api.generation == 0, "Network used")
	print("Drive wheel · ", checks, " checks · ", failures, " failures")
	drive.action("tour")
	viewer.queue_free()
	await process_frame
	quit(int(failures > 0))
