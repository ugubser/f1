extends "observe.gd"

## Exercise the game pack with a private HOME and loopback-only telemetry.
var errors := 0
var tests := 0


func start_check():
	super()
	if not is_instance_valid(viewer) or display != null:
		quit(1)
		return
	exercise.call_deferred()


func expect(ok: bool, why: String):
	tests += 1
	if not ok:
		errors += 1
		push_error(why)


func tap_key(k: Key):
	for pressed in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = k
		ev.pressed = pressed
		Input.parse_input_event(ev)
		Input.flush_buffered_events()
	sample()


func exercise():
	# A headless driver skips RendererCompositorRD. Exercise its directory
	# operations explicitly so the macOS temporary path regression is visible.
	var user_dir := DirAccess.open("user://")
	expect(user_dir != null and user_dir.get_current_dir() == "user://", "incorrect user data root")
	expect(
		(
			user_dir != null
			and user_dir.change_dir("shader_cache") == OK
			and user_dir.get_current_dir() == "user://shader_cache"
		),
		"shader cache path"
	)
	var probe := FileAccess.open("user://shader_cache/probe.bin", FileAccess.WRITE)
	expect(probe != null, "shader cache is not writable")
	if probe:
		probe.store_8(42)
		probe.close()
	viewer.set_process(false)
	var d = viewer.drive
	expect(d != null and d.track.id == 9523 and d.paused, "Monaco setup")
	expect(not banner.visible, "initial banner")
	d.controls.select(-1)
	d.resume()
	d.advance(0.1, Vector3(0, 1, 0), false)
	sample()
	expect(not d.paused and not banner.visible, "start")
	var dash = (
		load(get_script().resource_path.get_base_dir().get_base_dir().path_join("display.gd")).new()
	)

	expect(dash.session(d)[31] == 5 and dash.session(d)[30] == 1, "Monaco practice packet")
	var mouse := InputEventMouseButton.new()
	mouse.position = d.panel.get_viewport_transform() * Vector2(250, 220)
	mouse.button_index = MOUSE_BUTTON_LEFT
	mouse.pressed = true
	d.panel.buttons = {"pause": Rect2(200, 200, 120, 40)}
	Input.parse_input_event(mouse)
	Input.flush_buffered_events()
	sample()
	expect(d.paused and cause == "Pause clicked", "pause by mouse")
	mouse = mouse.duplicate()
	mouse.pressed = false
	Input.parse_input_event(mouse)
	Input.flush_buffered_events()
	tap_key(KEY_ENTER)
	d._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	sample()
	expect(d.paused and cause == "Window lost focus" and banner.visible, "no focus banner")
	d._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	tap_key(KEY_ENTER)
	expect(not d.paused and not banner.visible, "resume after focus")
	tap_key(KEY_SPACE)
	expect(d.paused and cause == "Keyboard pause" and banner.visible, "manual pause: " + cause)
	d._notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_OUT)
	sample()
	d._notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
	sample()
	expect(cause == "Keyboard pause", "overwrote manual pause")
	tap_key(KEY_ENTER)
	for wall in [true, false]:
		d.car.halt(wall)
		d.update(1. / 60.)
		sample()
		expect(
			d.paused and cause == ("Barrier impact" if wall else "Off track") and banner.visible,
			"missing incident banner"
		)
		tap_key(KEY_ENTER)
		expect(not d.paused and cause == "", "recovered")
	d.controls.select(11, true)
	sample()
	d._connection_changed(11, false)
	d._connection_changed(11, true)
	sample()
	expect(d.paused and cause == "Controller disconnected" and banner.visible, "rapid reconnect")
	d.controls.select(-1)
	d.resume()
	sample()
	tap_key(KEY_V)
	expect(d.views.editing and cause == "Driver views" and not banner.visible, "driver views")
	tap_key(KEY_ESCAPE)
	sample()
	expect(d.paused and not d.views.editing, "close views")
	d.action("circuit/9590")
	if d.pending_circuit:
		d.action("circuit/9590")
	await process_frame
	d = viewer.drive
	sample()
	expect(d.track.id == 9590 and not banner.visible, "switch to Monza")
	d.action("interactive")
	d.controls.select(-1)
	d.resume()
	for i in 430:
		d.update(1. / 60.)
	sample()
	expect(not d.paused and d.interactive, "interactive driving")
	for i in 120:
		d.advance(1. / 60., Vector3(0, 1, 0), false)
	var tel: PackedByteArray = dash.telemetry(d)
	var lap_data: PackedByteArray = dash.laps(d)
	var status: PackedByteArray = dash.status(d)
	expect(tel.size() == 1307 and tel.decode_u16(0) == 2020 and tel[5] == 6, "telemetry layout")
	expect(
		tel.decode_u16(24) == roundi(d.car.speed * 3.6) and tel[39] == d.car.gear, "speed and gear"
	)
	expect(tel.decode_u16(40) == roundi(d.car.rpm) and tel[43] <= 100, "rpm and lights")
	expect(dash.session(d)[31] == 11 and dash.session(d)[30] == 10, "Monza race packet")
	expect(
		(
			lap_data.size() == 1190
			and lap_data[68] == d.event_race.board.position
			and lap_data[69] == d.car.lap.number
		),
		"lap and position"
	)
	expect(abs(lap_data.decode_float(28) - d.car.lap.elapsed) < .001, "timing")
	expect(
		status.size() == 1344 and status[54] == dash.RUBBER[d.interactive.sim.player.compound],
		"tyre"
	)
	expect(tel[52] == roundi(d.interactive.sim.player.stint.temperature), "temperature")
	sample()
	await check_stream(d, dash)
	sample()
	d.interactive.sim.contact.crash = true
	d.car.halt(true)
	d.pause("Car contact")
	sample()
	expect(cause == "Car contact" and banner.visible, "car contact")
	d._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	sample()
	expect(cause == "Car contact" and banner.visible, "focus overwrote original cause")
	expect(not viewer.race.api.active and viewer.race.api.generation == 0, "API connected")
	d.action("tour")
	await process_frame
	expect(not banner.visible, "banner while touring")
	print(tests, " checks    ", errors, " failures")
	if not errors:
		record("All checks passed")
	quit(int(errors > 0))


# Receive complete batches on an ephemeral local port. The test never uses
# an address from the launcher or the wheel's usual port.
func receive_frame(rx: PacketPeerUDP, expected: Array, frame: int):
	var kinds := []
	var deadline := Time.get_ticks_msec() + 750
	while kinds.size() < expected.size() and Time.get_ticks_msec() < deadline:
		if rx.get_available_packet_count() == 0:
			await process_frame
			continue
		var data := rx.get_packet()
		expect(rx.get_packet_ip() == "127.0.0.1", "non-local sender")
		if data.size() < 24:
			expect(false, "short packet")
			return
		var kind := data[5]
		kinds.append(kind)
		expect(
			data.size() == {1: 251, 2: 1190, 4: 1213, 6: 1307, 7: 1344}.get(kind, 0),
			"packet length"
		)
		expect(data.decode_u16(0) == 2020 and data.decode_u32(18) == frame, "format and frame")
	expect(kinds == expected, "packet types on frame %d" % frame)


func check_stream(d, dash):
	for host in [
		"example.org",
		"0.0.0.0",
		"192.168.01.1",
		"172.32.0.1",
		"192.168.0.255",
		"::1",
		"198.51.100.2"
	]:
		expect(not dash.local_address(host), "accepted invalid destination")
	for host in ["10.0.0.8", "172.16.1.2", "172.31.42.9", "192.168.1.4"]:
		expect(dash.local_address(host), "rejected private destination")
	var rx := PacketPeerUDP.new()
	if rx.bind(0, "127.0.0.1") != OK or not dash.open("127.0.0.1", rx.get_local_port()):
		expect(false, "loopback unavailable")
		return
	var full := [1, 4, 2, 7, 6]
	dash.update(d, 0)
	await receive_frame(rx, full, 0)
	dash.update(d, 49999)
	expect(dash.frame == 1, "sent early")
	dash.update(d, 50000)
	await receive_frame(rx, [2, 7, 6], 1)
	dash.update(d, 1000000)
	dash.update(d, 1000001)
	await receive_frame(rx, [2, 7, 6], 2)
	expect(dash.frame == 3, "caught up in a burst")
	d._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	dash.update(d, 1100000)
	d._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	dash.update(d, 1200000)
	expect(d.paused and dash.frame == 3, "output continued across focus loss")
	d.resume()
	dash.update(d, 1200001)
	await receive_frame(rx, full, 3)
	dash.stop()
	dash.update(d, 1300000)
	expect(dash.frame == 4 and not dash.worker.is_started(), "worker did not stop")
	rx.close()
