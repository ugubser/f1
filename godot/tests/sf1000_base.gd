extends "sf1000_race.gd"
## Simulate both sides of a sleep/wake and USB re-enumeration. All three
## executables are fixtures, including the startup and racing helpers.
var startup_file := "user://base-%d.log" % OS.get_process_id()


class Starting:
	extends Simulated

	func _base_path() -> String:
		return ProjectSettings.globalize_path("res://tests/sf1000_base_fixture.py")

	func _wheel_ready(d) -> bool:
		var c = d.controls
		return c.device in [11, 12] and c.ready() and c.wheel


func requests() -> int:
	return FileAccess.get_file_as_string(startup_file).count("request\n")


func finish_check():
	var limit := Time.get_ticks_msec() + 3000
	while (dash.base.pending or dash.state == Dashboard.State.CHECKING) and Time.get_ticks_msec() < limit:
		await step()
	expect(not dash.base.pending and dash.state != Dashboard.State.CHECKING, "Startup did not finish")


func prepare():
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	var c = drive.controls
	c.select(-1)
	c.waiting_for_device = true
	c.waiting_for_wheel = true
	OS.set_environment("SF1000_BASE_CASE", "startup")
	dash.setup(prefs, false, true)
	expect(dash.base.pending and not dash.output, "Startup before display")
	var pid: int = dash.base.child.pid
	drive.action("pause")
	drive.resume()
	expect(drive.paused and dash.base.child.pid == pid, "One startup at a time")
	var until := Time.get_ticks_msec() + 1800
	while not dash.base.starting and dash.base.pending and Time.get_ticks_msec() < until:
		await step()
	expect(dash.base.starting and not dash.output, "One automatic request")
	await shot("base-startup")
	await finish_check()
	expect(requests() == 1 and dash.base.product == 0xb692, "Startup mode changed once")
	expect(dash.output and not dash.feedback and drive.paused, "Display ready before input arrives")
	fit_wheel()
	c.save()
	OS.set_environment("SF1000_BASE_CASE", "ready b692")
	dash.connect_usb(true)
	await finish_check()
	expect(requests() == 1 and dash.output and c.ready(), "Already active wheel left alone")


func wake():
	var c = drive.controls
	drive.resume()
	for i in 200:
		if dash.feedback and dash.feedback.frame > 0:
			break
		await step()
	expect(dash.running and dash.mode == "all", "Ordinary start uses all effects")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	drive._connection_changed(11, false)
	await links_idle()
	expect(drive.paused and c.disconnected and dash.recoverable(c), "Sleep paused the game")
	OS.set_environment("SF1000_BASE_CASE", "startup")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	await step()
	expect(requests() == 1 and not dash.base.pending, "Focus alone did not change USB mode")
	await shot("base-reconnect")
	await click("pause")
	expect(dash.base.pending, "Resume handles B691")
	await finish_check()
	expect(requests() == 2 and dash.output, "Wake prepares the new instance")
	# The new ID is assigned after the mode reply. Restore the saved axes.
	drive._connection_changed(12, true)
	expect(c.device == 12 and c.ready() and c.wheel and not c.disconnected, "Reclaimed saved wheel")
	drive.resume()
	expect(dash.feedback and dash.feedback.controller == 12 and dash.feedback.mode == 3, "Resumed on new ID")
	drive.pause()
	# Test the opposite event order. SDL comes back before startup replies.
	drive._connection_changed(12, false)
	OS.set_environment("SF1000_BASE_CASE", "ready b692")
	drive.action("pause")
	drive._connection_changed(11, true)
	await finish_check()
	expect(requests() == 2 and dash.output and c.device == 11 and c.ready(), "Early SDL reconnection")
	drive._connection_changed(11, false)
	OS.set_environment("SF1000_BASE_CASE", "absent")
	key(KEY_ENTER)
	await finish_check()
	expect(dash.needs_attention and "No TS-XW" in dash.base_error, "Missing base explained")
	await shot("base-missing")
	await click("keyboard")
	expect(c.keyboard and not dash.recoverable(c), "Keyboard fallback")
	drive.resume()
	expect(not drive.paused and not dash.feedback, "Keyboard remains usable")
	drive.pause()


func errors():
	for reply in ["ambiguous", "ready b693", "ready b691", "garbage"]:
		OS.set_environment("SF1000_BASE_CASE", reply)
		dash.connect_usb(true)
		await finish_check()
		expect(not dash.output and dash.needs_attention and requests() == 2, "Reject " + reply)
	OS.set_environment("SF1000_BASE_CASE", "startup")
	dash.connect_usb(true)
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	await finish_check()
	expect(not dash.output and "cancelled" in dash.note and requests() == 2, "No background request")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	OS.set_environment("SF1000_BASE_CASE", "repeat")
	dash.connect_usb(true)
	await finish_check()
	expect(not dash.output and requests() == 3, "No duplicate request")
	OS.set_environment("SF1000_BASE_CASE", "timeout")
	dash.connect_usb(true)
	await finish_check()
	expect(not dash.output and "did not appear" in dash.note and requests() == 4, "Mode timeout")
	OS.set_environment("SF1000_BASE_CASE", "silent")
	dash.connect_usb(true)
	var pid: int = dash.base.child.pid
	dash.base.deadline = Time.get_ticks_msec()
	await finish_check()
	await wait_for_exit(pid)
	expect(dash.needs_attention and not dash.base.pending, "Silent child timeout")
	OS.set_environment("SF1000_BASE_CASE", "ready b696")
	dash.connect_usb(true)
	await finish_check()
	expect(dash.output and dash.base.product == 0xb696, "Advanced wheel display without mode change")


func run():
	var args := OS.get_cmdline_user_args()
	if "--sf1000-usb" in args or "--sf1000" in args or "--wheel" in args or OS.get_name() != "macOS":
		quit(1)
		return
	OS.set_environment("SF1000_TEST_RECORDS", ProjectSettings.globalize_path(records))
	OS.set_environment("SF1000_RACE_RECORDS", ProjectSettings.globalize_path(feedback_file))
	OS.set_environment("SF1000_BASE_RECORDS", ProjectSettings.globalize_path(startup_file))
	OS.unset_environment("SF1000_TEST_UNPLUG")
	OS.unset_environment("SF1000_RACE_CASE")
	app = load("res://main.tscn").instantiate()
	app.preferences = prefs
	root.add_child(app)
	app.set_process(false)
	drive = app.drive
	drive.action("start/settings")
	drive.action("start/controls")
	drive.sound.muted = true
	dash = Starting.new()
	drive.dashboard = dash
	for i in 6:
		await process_frame
	await prepare()
	await wake()
	await errors()
	app.queue_free()
	await process_frame
	for file in [startup_file, records, feedback_file, prefs, prefs.get_basename() + "-pauses.log", prefs.get_basename() + "-drive.cfg"]:
		if FileAccess.file_exists(file):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	print("TS-XW startup and wake · ", checks, " checks · ", failed, " failures")
	quit(int(failed > 0))
