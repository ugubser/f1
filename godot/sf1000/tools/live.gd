extends SceneTree
## Checkout-only steering tools. The game owns both dashboard routes, so
## pause, Turn off, circuit changes and USB failures have one code path.
var viewer
var force
var bench


func _initialize():
	start.call_deferred()


func start():
	viewer = load("res://main.tscn").instantiate()
	root.add_child(viewer)
	current_scene = viewer
	var mac := OS.get_name() == "macOS"
	if mac and "--ffb" not in OS.get_cmdline_user_args():
		bench = load("res://sf1000/tools/steering.gd").new()
		if viewer.drive:
			viewer.drive.force_tests = bench
			if "--steering-check" in OS.get_cmdline_user_args():
				bench.show(viewer.drive)
	if viewer.drive and not (bench and bench.opened):
		viewer.drive.dashboard.connect_usb("--ffb" not in OS.get_cmdline_user_args())
		if mac and "--feedback-menu" in OS.get_cmdline_user_args():
			viewer.drive.action("dashboard")
	if "--ffb" in OS.get_cmdline_user_args():
		force = load("res://sf1000/tools/force.gd").new()
		force.helper_name = "force feedback"
		var helper := ProjectSettings.globalize_path(
			"res://build/sf1000" if mac else "res://build/sf-force.exe"
		)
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
		bench.tick(d, Time.get_ticks_msec())
		if d and bench.opened:
			d.panel.queue_redraw()
	if force:
		force.poll()
		if not force.failed:
			force.update(d, now)


func _finalize():
	if bench:
		bench.shutdown()
	if force:
		force.stop()
