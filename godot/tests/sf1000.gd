extends SceneTree
## Hardware-free pairing and lifecycle checks. Replace only the Mac neighbour
## lookup and redirect the real sender to a loopback receiver on a random port.
const Pairing = preload("res://sf1000/pairing.gd")
const Dashboard = preload("res://sf1000/dashboard.gd")
const RIM_IP := "192.168.1.50"
const MAC := "02:00:00:01:0a:fe"
const SECOND := "02:00:00:01:0a:01"
var failed := 0
var checks := 0
var prefs := "user://g53-%d.cfg" % OS.get_process_id()
var now := 1000000
var app
var drive
var dash: TestDash
var rx := PacketPeerUDP.new()
var capture := OS.get_environment("F1_GP_CAPTURE")


class TestDash:
	extends "res://sf1000/dashboard.gd"
	var port := 0
	var allow := true
	var waiting := false
	var release := Semaphore.new()

	func _verify(_address: String, _hardware: String) -> String:
		if waiting:
			release.wait()
		return "" if allow else "No matching rim. Check Wi-Fi and both addresses, then retry."

	func _open_sender(_address: String) -> Display:
		var sender := Display.new()
		return sender if sender.open("127.0.0.1", port) else null


func expect(ok: bool, description: String):
	checks += 1
	if not ok:
		failed += 1
		push_error(description)


func _initialize():
	run.call_deferred()


func validation():
	var row := "? (" + RIM_IP + ") at 2:0:0:1:a:fe on en0 ifscope [ethernet]"
	expect(Pairing.matches(row, RIM_IP, MAC), "Short MAC octets")
	expect(Pairing.canonical_mac("02-00-00-01-0A-FE") == MAC, "Mac separators")
	expect(not Pairing.matches(row, RIM_IP, SECOND), "Wrong rim")
	expect(not Pairing.matches(row, "192.168.1.5", MAC), "Wrong RIM_IP")
	for invalid in [
		"",
		"10.0.0.1",
		"0:0:0:1:2:3",
		"ff:ff:ff:ff:ff:ff",
		"01:00:00:01:02:03",
		"00:00:00:00:00:00",
		"02:01:0g:01:02:03",
		MAC + "\nBAD",
		"-1:00:00:00:00:00"
	]:
		expect(Pairing.canonical_mac(invalid) == "", "Bad MAC accepted")
	for item in [
		"",
		"0.0.0.0",
		"172.15.1.8",
		"172.32.1.0",
		"192.168.1.255",
		"198.51.100.2",
		"../file",
		"127.0.0.1",
		"::1",
		"192.168.1.3\nX",
		"10.0.0.33:42",
		"192.168.001.2"
	]:
		expect(not Dashboard.Display.local_address(item), "Invalid recipient")
	for item in ["10.0.0.1", "172.16.1.5", "172.31.1.10", RIM_IP]:
		expect(Dashboard.Display.local_address(item), "Rejected local IPv4")
	var info := Pairing.new()
	info.setup(prefs)
	var original := FileAccess.open(info.path, FileAccess.WRITE)
	original.store_string(RIM_IP + " 02-00-00-01-0A-FE")
	original.close()
	info.read(info.path)
	expect(info.ip == RIM_IP and info.mac == MAC, "Legacy pairing file")
	expect(not info.store("example.org", MAC), "Persisted invalid destination")
	expect(info.store("", ""), "Reset pairing")


func settle():
	var deadline := Time.get_ticks_msec() + 2000
	while dash._probe.is_started() and Time.get_ticks_msec() < deadline:
		await process_frame
		dash.update(drive, now)
	expect(not dash._probe.is_started(), "Check did not finish")


func shot(which: String):
	if not capture:
		return
	drive.panel.queue_redraw()
	await RenderingServer.frame_post_draw
	expect(root.get_texture().get_image().save_png(capture.path_join(which + ".png")) == OK, which)


func click(action: String):
	if not capture:
		drive.action(action)
		return
	drive.panel.queue_redraw()
	await RenderingServer.frame_post_draw
	var rect: Rect2 = drive.panel.buttons.get(action, Rect2())
	expect(
		rect.has_area() and drive.panel.hit_test(rect.get_center()) == action,
		"Missing or covered " + action
	)
	if not rect.has_area():
		return
	var point: Vector2 = drive.panel.get_viewport_transform() * rect.get_center()
	for down in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		e.position = point
		Input.parse_input_event(e)
		Input.flush_buffered_events()


func key(code: Key):
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.pressed = down
		Input.parse_input_event(e)
		Input.flush_buffered_events()


func type_text(value: String):
	for letter in value:
		var event := InputEventKey.new()
		event.unicode = letter.unicode_at(0)
		event.pressed = true
		Input.parse_input_event(event)
		Input.flush_buffered_events()


func pairing():
	var panel = drive.dash_menu
	await click("dashboard")
	expect(panel.opened, "Missing pairing menu")
	key(KEY_SPACE)
	expect(drive.paused, "Unintended start in dashboard")
	await shot("sf1000-pair")
	panel.address.grab_focus()
	panel.address.edit()
	type_text("example.org")
	key(KEY_ENTER)
	await process_frame
	expect(panel.hardware.has_focus(), "Enter should focus the MAC field")
	type_text(MAC)
	expect(panel.address.text == "example.org" and panel.hardware.text == MAC, "Native text entry")
	key(KEY_ENTER)
	await process_frame
	expect(
		dash.state == Dashboard.State.FAILED and not dash._probe.is_started(), "Probed a hostname"
	)
	panel.address.text = RIM_IP
	dash.allow = false
	await click("pair")
	await settle()
	expect(not dash.output and dash.pair.ip.is_empty(), "Unverified pairing saved")
	await shot("sf1000-failed")
	dash.allow = true
	dash.waiting = true
	await click("pair")
	expect(dash.state == Dashboard.State.CHECKING, "Expected background check")
	await click("output_off")
	dash.release.post()
	await settle()
	expect(
		not dash.output and dash.state == Dashboard.State.OFF, "Late response switched telemetry on"
	)
	dash.waiting = false
	await click("pair")
	await settle()
	expect(dash.output and dash.state == Dashboard.State.READY, "No sender")
	if not dash.output:
		return
	expect(dash.output.frame == 0 and dash.status(true).contains("Matched"), "Sent before driving")
	var saved := Dashboard.new()
	saved.setup(prefs, false)
	expect(
		saved.state == Dashboard.State.OFF and saved.pair.ip == RIM_IP and saved.pair.mac == MAC,
		"Pairing did not survive launch or enabled implicitly"
	)
	if OS.get_name() in ["macOS", "Linux"]:
		expect(
			FileAccess.get_unix_permissions(dash.pair.path) == Pairing.PRIVATE,
			"Pairing file permissions"
		)
	await shot("sf1000-matched")
	# Turning off keeps the saved pairing. A new opted-in session still
	# has to revalidate before creating its first output worker.
	await click("output_off")
	expect(not dash.wanted and not dash.output and dash.pair.mac == MAC, "Turn off")
	dash = TestDash.new()
	dash.port = rx.get_local_port()
	drive.dashboard = dash
	dash.setup(prefs, true)
	expect(not dash.output and dash.state == Dashboard.State.CHECKING, "Trusted stale pairing")
	await settle()
	expect(dash.output and dash.output.frame == 0, "Rechecked pairing")
	await click("dash_done")
	expect(not panel.opened and not panel.address.visible, "Leaked input fields")


func packets(expected: Array, frame: int):
	var found := []
	var deadline := Time.get_ticks_msec() + 1500
	while found.size() < expected.size() and Time.get_ticks_msec() < deadline:
		if not rx.get_available_packet_count():
			await process_frame
			continue
		var data := rx.get_packet()
		expect(rx.get_packet_ip() == "127.0.0.1", "Unexpected sender")
		var kind := data[5]
		found.append(kind)
		expect(
			data.size() == {1: 251, 2: 1190, 4: 1213, 6: 1307, 7: 1344}.get(kind, 0),
			"Packet length"
		)
		expect(data.decode_u16(0) == 2020 and data.decode_u32(18) == frame, "Packet header")
		if kind == 6:
			expect(
				data.decode_u16(24) == roundi(drive.car.speed * 3.6) and data[39] == drive.car.gear,
				"Speed and gear"
			)
			expect(data.decode_u16(40) == roundi(drive.car.rpm), "Engine speed")
			expect(data[43] == drive.car.gearbox.lights(), "Rim and HUD lights disagree")
			expect(data[-1] == drive.car.gearbox.suggested(), "Shift cue on rim")
		elif kind == 1:
			expect(
				data[31] == {9523: 5, 9590: 11, 9606: 12, 9644: 255, 9598: 20, 9507: 255}.get(
					drive.track.id, drive.Catalog.track_id_2020(drive.track.id)
				),
				"Track ID"
			)
			expect(data.decode_u16(28) == drive.track.length, "Circuit length")
			expect(data[37] == drive.track.pit_kmh, "Pit speed limit")
		elif kind == 7 and drive.interactive:
			expect(
				data[54] == Dashboard.Display.RUBBER[drive.interactive.sim.player.stint.compound],
				"Compound"
			)
	expect(found == expected, "Incomplete batch " + str(found))


func telemetry():
	drive.resume()
	drive.advance(.1, Vector3(0, 1, 0), false)
	var all_packets := [1, 4, 2, 7, 6]
	dash.update(drive, now)
	await packets(all_packets, 0)
	dash.update(drive, now + 49999)
	expect(dash.output.frame == 1, "Oversent")
	dash.update(drive, now + 50000)
	await packets([2, 7, 6], 1)
	now += 1000000
	dash.update(drive, now)
	dash.update(drive, now + 1)
	await packets([2, 7, 6], 2)
	expect(dash.output.frame == 3, "Catch-up burst")
	key(KEY_SPACE)
	expect(drive.paused and drive.history.cause == "Keyboard pause", "Pause source")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	expect(drive.history.cause == "Keyboard pause" and drive.reason == "", "Overwrote first cause")
	dash.update(drive, now + 100000)
	expect(dash.output.frame == 3, "Sent in pause")
	await shot("sf1000-paused")
	drive.action("transmission/2")
	key(KEY_ENTER)
	expect(not drive.paused and drive.history.cause == "", "Explicit resume")
	now += 200000
	dash.update(drive, now)
	await packets(all_packets, 3)
	for i in 200:
		drive.advance(1. / 60., Vector3(0, 1, 0), false)
	expect(drive.car.gearbox.lights() == 100 and drive.car.gearbox.suggested() == 2, "Redline")
	now += 50000
	dash.update(drive, now)
	await packets([2, 7, 6], 4)
	key(KEY_X)
	expect(drive.car.gear == 2 and drive.car.gearbox.lights() < 100, "Manual upshift")
	now += 50000
	dash.update(drive, now)
	await packets([2, 7, 6], 5)
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	expect(drive.paused and drive.history.cause == "Window lost focus", "Focus loss")
	drive.resume()
	drive.controls.select(11, true)
	drive._connection_changed(11, false)
	drive._connection_changed(11, true)
	expect(
		drive.paused and drive.history.cause == "Controller disconnected",
		"Reconnection changed pause reason"
	)
	drive.controls.select(-1)
	drive.change_mode("interactive")
	drive.action("distance/10")
	drive.resume()
	drive.update(.01)
	await packets(all_packets, 0)
	var sender = dash.output
	now = Time.get_ticks_usec() + 65000000
	dash.allow = false
	dash.update(drive, now)
	expect(dash.state == Dashboard.State.CHECKING, "Missing periodic address check")
	await settle()
	expect(
		dash.state == Dashboard.State.FAILED and not sender.worker.is_started() and not dash.output,
		"Missing stop after DHCP changed"
	)
	expect(not drive.paused, "Telemetry failure paused simulation")
	drive.interactive.sim.contact.crash = true
	drive.car.halt(true)
	drive.pause("Car contact")
	expect(drive.history.cause == "Car contact" and drive.history.recent.size() == 3, "History")
	var saved := FileAccess.get_file_as_string(drive.history.path)
	expect(
		"Keyboard pause" in saved and "Controller disconnected" in saved and "Car contact" in saved,
		"History persistence"
	)
	expect(RIM_IP not in saved and MAC not in saved and "KEY_" not in saved, "Sensitive history")
	await click("dashboard")
	await shot("sf1000-history")
	dash.allow = true
	await click("pair")
	await settle()
	expect(dash.output and drive.paused and dash.output.frame == 0, "Reconnect started driving")
	await click("forget")
	var fresh := Pairing.new()
	fresh.setup(prefs)
	expect(fresh.ip == "" and fresh.mac == "" and not dash.wanted, "Forget did not persist")
	key(KEY_ESCAPE)
	expect(not drive.dash_menu.opened and drive.paused, "Exit dashboard")
	drive.action("tour")
	app.open_drive()
	drive = app.drive
	expect(
		drive.dashboard.state == Dashboard.State.OFF and not drive.dash_menu.opened,
		"Replayed the launch request after leaving Drive"
	)


func run():
	validation()
	app = load("res://main.tscn").instantiate()
	app.preferences = prefs
	root.add_child(app)
	app.set_process(false)
	drive = app.drive
	if (
		not drive
		or drive.track.id not in drive.Catalog.entries
		or rx.bind(0, "127.0.0.1") != OK
	):
		push_error("Need Drive and a loopback socket")
		quit(1)
		return
	drive.controls.select(-1)
	if "--sf1000" in OS.get_cmdline_user_args():
		expect(drive.dash_menu.opened and not drive.dashboard.output, "Unpaired SF1000 shortcut")
		await click("dash_done")
	else:
		expect(not drive.dash_menu.opened and not drive.dashboard.output, "Standard launcher")
	await click("start/settings")
	await click("start/controls")
	dash = TestDash.new()
	dash.port = rx.get_local_port()
	dash.setup(prefs, false)
	drive.dashboard = dash
	await pairing()
	if dash.output:
		await telemetry()
	expect(not app.race.api.active and app.race.api.generation == 0, "Connected to replay")
	app.queue_free()
	await process_frame
	expect(not dash.output and not dash._probe.is_started(), "Leaked worker")
	rx.close()
	for suffix in ["-sf1000.cfg", "-pauses.log", "-drive.cfg", ".cfg"]:
		var path: String = prefs.get_basename() + suffix
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	print("SF1000 · ", checks, " checks · ", failed, " failures")
	quit(int(failed > 0))
