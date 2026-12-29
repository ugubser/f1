extends SceneTree
## Opt-in checkout launcher. Normal launches are unchanged.
var viewer
var display
var force
var bench
var binary := ""
var restore_display := false


func _initialize():
	start.call_deferred()


func start_display():
	display = load("res://sf1000/tools/usb.gd").new()
	if display.start(binary):
		print("SF1000 USB enabled. Telemetry starts when you drive.")
	else:
		push_warning("Could not start SF1000 USB helper. Driving continues.")
		display = null


func start():
	viewer = load("res://main.tscn").instantiate()
	root.add_child(viewer)
	current_scene = viewer
	var mac := OS.get_name() == "macOS"
	binary = ProjectSettings.globalize_path("res://build/sf1000" + ("" if mac else ".exe"))
	if mac and "--ffb" not in OS.get_cmdline_user_args():
		bench = load("res://sf1000/tools/steering.gd").new()
		if viewer.drive:
			viewer.drive.force_tests = bench
			if "--steering-check" in OS.get_cmdline_user_args():
				bench.show(viewer.drive)
	if bench and bench.opened:
		restore_display = true
	else:
		start_display()
	if "--ffb" in OS.get_cmdline_user_args():
		force = load("res://sf1000/tools/force.gd").new()
		force.helper_name = "force feedback"
		var helper := binary if mac else ProjectSettings.globalize_path("res://build/sf-force.exe")
		var args := PackedStringArray(["--force", str(OS.get_process_id())])
		if not mac and "--firm" in OS.get_cmdline_user_args():
			args.append("--firm")
			print("Firm spring selected. Maximum spring request 16%, damping 2%.")
		if force.start(helper, args):
			print("Force feedback requested. Requires a supported driver and a moving car.")
		else:
			push_warning("Could not start force feedback. Driving continues.")
			force = null
	if viewer.drive:
		print("Drive initial pause state: ", viewer.drive.paused)
	process_frame.connect(sample)


func sample():
	var d = viewer.drive if is_instance_valid(viewer) else null
	var now := Time.get_ticks_usec()
	if bench:
		if d and not d.force_tests:
			d.force_tests = bench
			d.panel.queue_redraw()
		if bench.opened and display:
			# The display closes its HID session on EOF. Wait for its process
			# to release both the device and lock before enabling Prepare.
			bench.waiting_display = display.child.get("pid", 0) if not display.failed else 0
			display.stop()
			display = null
			restore_display = true
		bench.tick(d, Time.get_ticks_msec())
		if bench.opened or bench.active or bench.waiting_display or bench.locked:
			if d and bench.opened:
				d.panel.queue_redraw()
			return
		if restore_display:
			restore_display = false
			start_display()
	for output in [display, force]:
		if output:
			output.poll()
			if not output.failed:
				output.update(d, now)


func _finalize():
	if bench:
		bench.shutdown()
	if force:
		force.stop()
	if display:
		display.stop()
