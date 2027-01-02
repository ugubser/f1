extends "sf1000.gd"
## Use the real USB worker with an inert child on macOS. No HID device,
## real network address, saved profile or force command is used.
const RECORD := 80
var records := "user://usb-%d.bin" % OS.get_process_id()


class Wired:
	extends TestDash
	var missing := false

	# The external test script also runs against the exported PCK. The
	# inert fixtures always stay beside it, outside the shipping game.
	func fixture(file: String) -> String:
		var script: Script = Engine.get_main_loop().get_script()
		return ProjectSettings.globalize_path(script.resource_path.get_base_dir().path_join(file))

	func _usb_path() -> String:
		return fixture("sf1000_usb_fixture.py" + (".missing" if missing else ""))


func count() -> int:
	if not FileAccess.file_exists(records):
		return 0
	return FileAccess.get_file_as_bytes(records).size() / RECORD


func read_sample() -> PackedByteArray:
	var before := count()
	now += Dashboard.Display.INTERVAL
	dash.update(drive, now)
	var until := Time.get_ticks_msec() + 3000
	while count() == before and Time.get_ticks_msec() < until:
		await process_frame
	expect(count() == before + 1, "Expected one new sample on the USB pipe")
	if count() <= before:
		var empty := PackedByteArray()
		empty.resize(RECORD)
		return empty
	return FileAccess.get_file_as_bytes(records).slice(before * RECORD)


func wait_for_exit(pid: int):
	var until := Time.get_ticks_msec() + 3000
	while OS.is_process_running(pid) and Time.get_ticks_msec() < until:
		await process_frame
	expect(not OS.is_process_running(pid), "USB child still running")


func handoff():
	await click("dashboard")
	drive.dash_menu.address.text = RIM_IP
	drive.dash_menu.hardware.text = MAC
	dash.waiting = true
	await click("pair")
	expect(dash.state == Dashboard.State.CHECKING, "Pending Wi-Fi pairing")
	await click("usb")
	dash.release.post()
	await settle()
	dash.waiting = false
	expect(dash.usb and dash.output is Dashboard.USB, "Late Wi-Fi check took over USB")
	expect(not drive.dash_menu.address.visible and not drive.dash_menu.hardware.visible, "Fields over USB")
	expect(usb_ready() and count() == 0, "USB sent before the car started")
	await shot("usb-ready")
	await click("dash_done")
	var child: int = dash.output.child.pid
	drive.action("transmission/2")
	# Simulate both sides of window activation. Test windows on macOS may
	# start in the background even after receiving a synthetic click.
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	drive.resume()
	expect(drive.paused and count() == 0, "USB resumed while unfocused")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	drive.resume()
	expect(not drive.paused, "Foreground start")
	for i in 200:
		drive.advance(1. / 60., Vector3(0., 1., 0.), false)
	var frame := await read_sample()
	expect(frame[4] == 49 and frame[5] == 15, "Manual first gear at the shift lights")
	expect(frame.decode_u16(8) == roundi(drive.car.speed * 36.), "USB speed")
	key(KEY_X)
	frame = await read_sample()
	expect(frame[4] == 50 and frame[5] == roundi(drive.car.gearbox.lights() * .15), "Upshift")
	dash.update(drive, now + 49000)
	expect(dash.output.frame == 2, "USB exceeded 20 Hz")
	key(KEY_SPACE)
	dash.update(drive, now + 100000)
	expect(drive.paused and dash.output.frame == 2, "USB sent on pause")
	drive.change_mode("interactive")
	var generation := frame.decode_u16(78)
	var circuits: Array = drive.Catalog.entries.keys()
	circuits.erase(drive.track.id)
	circuits.append(drive.track.id)
	for id in circuits:
		app.open_drive(id)
		drive = app.drive
		drive.sound.muted = true
		expect(drive.paused and drive.interactive and drive.track.id == id, "Circuit switch")
		expect(drive.dashboard == dash and dash.output.child.pid == child, "Reopened USB")
		drive.action("distance/%d" % drive.track.full_laps)
		drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
		drive.resume()
		frame = await read_sample()
		expect(frame[7] == 0 and frame.decode_u16(78) != generation, "Stale display session")
		var starters := 19 if id == drive.Venues.MELBOURNE else 20
		expect(frame[60] == 2 and frame.decode_u16(18) == starters, "Interactive tyres and grid")
		expect(frame.decode_u16(28) == drive.track.full_laps, "Wrong USB lap count")
		expect(frame.decode_u16(16) == drive.track.recorded_slot, "Wrong USB grid position")
		generation = frame.decode_u16(78)
		drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
		drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
		dash.update(drive, now + 60000)
		expect(drive.paused and dash.output.frame == 1, "USB sent after focus loss")
	await click("dashboard")
	await click("output_off")
	await wait_for_exit(child)
	expect(not dash.usb and not dash.output and drive.dash_menu.address.visible, "Disable USB")
	drive.dash_menu.address.text = RIM_IP
	drive.dash_menu.hardware.text = MAC
	await click("pair")
	await settle()
	expect(dash.output and not dash.usb, "Back to Wi-Fi")
	var wifi := dash.output
	dash.missing = true
	await click("usb")
	expect(not wifi.worker.is_started() and dash.usb and dash.needs_attention, "Missing helper")
	await shot("usb-unavailable")
	dash.missing = false
	OS.set_environment("SF1000_TEST_UNPLUG", "1")
	await click("usb")
	OS.unset_environment("SF1000_TEST_UNPLUG")
	expect(usb_ready() and dash.pair.mac == MAC, "USB retry lost Wi-Fi pairing")
	await click("dash_done")
	child = dash.output.child.pid
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	drive.resume()
	await read_sample()
	await wait_for_exit(child)
	dash.update(drive, now + 90000)
	expect(dash.needs_attention and not dash.output and not drive.paused, "Failure stopped race")
	drive.pause()
	await click("dashboard")
	await click("usb")
	await click("dash_done")
	expect(usb_ready(), "Recover after disconnect")
	child = dash.output.child.pid
	drive.action("tour")
	await wait_for_exit(child)
	app.open_drive()
	expect(app.drive.dashboard.state == Dashboard.State.OFF, "Restarted output on returning from Tour")


func usb_ready() -> bool:
	return drive.paused and dash.usb and dash.state == Dashboard.State.READY


func run():
	if "--sf1000-usb" in OS.get_cmdline_user_args() or "--sf1000" in OS.get_cmdline_user_args():
		quit(1)
		return
	OS.set_environment("SF1000_TEST_RECORDS", ProjectSettings.globalize_path(records))
	OS.unset_environment("SF1000_TEST_UNPLUG")
	app = load("res://main.tscn").instantiate()
	app.preferences = prefs
	root.add_child(app)
	app.set_process(false)
	drive = app.drive
	if not drive or drive.track.id != 9523 or rx.bind(0, "127.0.0.1") != OK:
		push_error("Run with -- --drive monaco")
		quit(1)
		return
	drive.controls.select(-1)
	drive.action("start/settings")
	drive.action("start/controls")
	drive.sound.muted = true
	dash = Wired.new()
	dash.port = rx.get_local_port()
	dash.setup(prefs, false)
	drive.dashboard = dash
	await handoff()
	app.queue_free()
	await process_frame
	rx.close()
	OS.unset_environment("SF1000_TEST_RECORDS")
	for file in [records, prefs, prefs.get_basename() + "-sf1000.cfg",
			prefs.get_basename() + "-pauses.log", prefs.get_basename() + "-drive.cfg"]:
		if FileAccess.file_exists(file):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	print("USB dashboard · ", checks, " checks · ", failed, " failures")
	quit(int(failed > 0))
