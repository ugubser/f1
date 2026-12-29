extends SceneTree
## Offline Drive, synthetic controller and a child with no HID dependencies.
const Steering = preload("steering.gd")
const Bindings = preload("res://drive/bindings.gd")
var viewer
var d
var bench := Steering.new()
var checks := 0
var errors := 0
var capture := OS.get_environment("F1_GP_CAPTURE")


class TestDashboard:
	extends "res://sf1000/dashboard.gd"

	func _usb_path() -> String:
		return ProjectSettings.globalize_path("res://tests/sf1000_usb_fixture.py")

	func _verify(_address: String, _hardware: String) -> String:
		return "Unexpected pairing attempt"


func _initialize():
	if "--sf1000" in OS.get_cmdline_user_args() or "--sf1000-usb" in OS.get_cmdline_user_args():
		quit(1)
		return
	OS.set_environment("SF1000_TEST_RECORDS", "/dev/null")
	bench.helper = ProjectSettings.globalize_path("res://tests/sf1000_panel_fixture.py")
	run.call_deferred()


func expect(ok: bool, why: String):
	checks += 1
	if not ok:
		errors += 1
		push_error(why)


func shot(name: String):
	if capture.is_empty():
		return
	d.panel.queue_redraw()
	await RenderingServer.frame_post_draw
	expect(root.get_texture().get_image().save_png(capture.path_join(name + ".png")) == OK, name)


func click(id: String):
	if capture.is_empty():
		d.action(id)
		return
	d.panel.queue_redraw()
	await RenderingServer.frame_post_draw
	expect(d.panel.buttons.has(id), "Missing " + id)
	if not d.panel.buttons.has(id):
		return
	var event := InputEventMouseButton.new()
	event.pressed = true
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = d.panel.buttons[id].get_center()
	d.handle(event)


func key(code: Key):
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	d.handle(event)


func wait_for(stage := ""):
	var deadline := Time.get_ticks_msec() + 4000
	while bench.active and Time.get_ticks_msec() < deadline:
		bench.tick(d, Time.get_ticks_msec())
		if stage and bench.stage == stage:
			return
		await process_frame
	expect(not stage and not bench.active, "Waiting for " + stage + ", got " + bench.stage)


func wait_for_display_exit():
	var deadline := Time.get_ticks_msec() + 2000
	while bench.waiting_display and Time.get_ticks_msec() < deadline:
		await process_frame
		bench.tick(d, Time.get_ticks_msec())
	expect(not bench.waiting_display, "Display helper did not release its pipe")


func run():
	if 11 in Input.get_connected_joypads():
		push_error("The test needs an unused device ID 11")
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_process_unhandled_input(false)
	viewer.set_quality(3)
	d = viewer.drive
	d.force_tests = bench
	d.dashboard = TestDashboard.new()
	# Drain window creation notifications before driving the synthetic
	# focus transitions. These tests never run the real USB executable.
	for i in 10:
		await process_frame
	d._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	var c = d.controls
	c.select(11, true)
	c.name = "Thrustmaster TS-XW Racer"
	c.binding = null
	await shot("uncalibrated")
	c.binding = Bindings.new(false, true)
	c.binding.steering = 0
	c.binding.throttle = 1
	c.binding.left = -.3
	c.binding.right = .3
	c.binding.full = 1.
	c.binding.pedals.brake = 2
	c.binding.pedals.pressed = 1.
	expect(c.binding.valid() and c.assign("pause_button", 12).is_empty(), "Synthetic wheel")
	d.dashboard.connect_usb()
	expect(d.dashboard.output and d.dashboard.usb, "Inert display unavailable")
	var first_pid: int = d.dashboard.output.child.pid
	await shot("setup")
	await click("force_tests")
	expect(not d.dashboard.output and bench.waiting_display == first_pid, "Display suspended")
	await wait_for_display_exit()
	expect(d.paused and bench.opened and not bench.active, "Opening without output")
	await shot("spring")
	key(KEY_ENTER)
	d.action("pause")
	d.resume()
	var paddle := InputEventJoypadButton.new()
	paddle.device = 11
	paddle.button_index = 12
	paddle.pressed = true
	d.handle(paddle)
	expect(d.paused and bench.opened and not bench.active, "Mapped paddle and keyboard consumed")
	bench.waiting_display = 12345
	d.action("bench_prepare")
	expect(not bench.active, "Never start until dashboard has exited")
	bench.waiting_display = 0
	await click("bench_baseline")
	await shot("baseline")
	await click("bench_prepare")
	expect(bench.stage == "countdown" and bench.active and bench.child.is_empty(), "Visual countdown only")
	var start: int = bench.baseline_at
	d.action("bench_damper")
	expect(bench.effect == "baseline", "Baseline cannot switch to powered output")
	for ms in [0, 700, 2100, 3550, 4999]:
		bench.tick(d, start + ms)
		expect(bench.stage == "active" and bench.elapsed == ms and bench.level == 0
			and bench.child.is_empty(), "Unpowered guide at %d ms" % ms)
		for kind in ["spring", "damper"]:
			if ms >= 700:
				expect(Steering.Sheet.cue(kind, ms)[0] == Steering.Sheet.cue("baseline", ms)[0],
					"Matching movement cue in " + kind)
		if ms == 2100:
			await shot("baseline-hold")
	bench.tick(d, start + 5000)
	expect(not bench.active and bench.finished and bench.stage == "done"
		and bench.stops == 0 and bench.child.is_empty(), "Baseline ends without USB")
	d.action("bench_prepare")
	key(KEY_ESCAPE)
	expect(not bench.active and not bench.locked and bench.stage == "cancelled", "Baseline cancellation")
	d.action("bench_prepare")
	bench.tick(d, bench.baseline_at + 5000)
	await click("bench_spring")
	expect(bench.level == 0 and bench.elapsed == 0 and not bench.finished, "Clean handoff to spring")
	await click("bench_prepare")
	expect(bench.active, "Prepared")
	await wait_for("tap")
	await shot("tap")
	await wait_for("active")
	expect(bench.level == 800 and bench.position == .125, "Spring request and steering input")
	await shot("active")
	d.action("bench_damper")
	expect(bench.effect == "spring", "No switching mid-hold")
	key(KEY_ESCAPE)
	await wait_for()
	expect(bench.stage == "cancelled" and d.paused and bench.opened, "Esc cancels without resume")
	await click("bench_damper")
	expect(bench.effect == "damper" and bench.level == 0, "Separate selection")
	await click("bench_prepare")
	await wait_for()
	expect(bench.stage == "released" and bench.stops == 2, "Fragmented release confirmation")
	expect(bench.elapsed == 2790 and bench.level == 200, "Actual test duration and peak")
	await shot("released")
	await click("bench_spring")
	d.action("bench_prepare")
	await wait_for("active")
	d._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	await wait_for()
	expect(d.paused and not bench.active and bench.stage == "cancelled", "Focus stops")
	d._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	d.action("bench_prepare")
	await wait_for("tap")
	d._connection_changed(11, false)
	await wait_for()
	expect(d.paused and not bench.active and bench.stage == "cancelled", "Unplug stops")
	d._connection_changed(11, true)
	key(KEY_ESCAPE)
	expect(not bench.opened and d.paused, "Back to setup")
	bench.tick(d, Time.get_ticks_msec())
	expect(d.dashboard.usb and d.dashboard.output and d.dashboard.output.child.pid != first_pid,
		"Restore display after confirmed stop")
	var invalid = Steering.new()
	expect(not invalid.consume("test active 32768 801 12 0"), "Impossible request")
	expect(not invalid.consume("end unexpected 32768 0 0 0"), "Unexpected terminal message")
	expect(invalid.consume("end done 32768 800 4900 1") and invalid.locked, "Missing stop locks tests")
	expect(not invalid.consume("end done 32768 800 4900 2"), "Late final message")
	invalid = Steering.new()
	expect(invalid.consume("test active 32768 800 600 0"), "Reported spring force")
	expect(invalid.consume("end cancelled 32768 0 0 0") and invalid.locked, "Lost stop receipt")
	for reason in ["heartbeat", "late", "stale", "delayed", "write_failed"]:
		var interrupted = Steering.new()
		expect(interrupted.consume("end %s 32768 333 125 2" % reason)
			and interrupted.stage == reason and not interrupted.locked, "Clear warning for " + reason)
	# A synthetic reconnection has no SDL device record to restore the model name.
	c.select(11, true)
	c.name = "Thrustmaster TS-XW Racer"
	d.action("force_tests")
	await wait_for_display_exit()
	OS.set_environment("F1_TEST_STALLED_STOP", "1")
	d.action("bench_prepare")
	OS.unset_environment("F1_TEST_STALLED_STOP")
	await wait_for("active")
	key(KEY_SPACE)
	# Simulate a stalled helper and verify even a subsequent reply will
	# leave new output disabled until the application has been closed.
	await wait_for()
	d.action("bench_prepare")
	expect(bench.locked and bench.stage == "cut_power" and not bench.active, "Locked after failed stop")
	await shot("unconfirmed")
	key(KEY_ESCAPE)
	bench.tick(d, Time.get_ticks_msec())
	expect(d.dashboard.locked and not d.dashboard.output, "Failed stop restarted dashboard")
	d.action("dashboard")
	d.action("usb")
	d.action("pair")
	expect(not d.dashboard.output and not d.dashboard._probe.is_started(), "Manual restart after failed stop")
	expect(d.dash_menu.opened and not d.dash_menu.address.visible, "Locked routes still visible")
	await shot("display-locked")
	d.action("dash_done")
	OS.unset_environment("SF1000_TEST_RECORDS")
	expect(not viewer.race.api.active, "No network")
	print("Steering panel · ", checks, " checks · ", errors, " failures")
	bench.shutdown()
	viewer.queue_free()
	await process_frame
	quit(int(errors > 0))
