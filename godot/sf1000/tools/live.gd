extends SceneTree
## Opt-in Windows launcher for a Drive checkout. Normal launches are unchanged.
var viewer
var display


func _initialize():
	start.call_deferred()


func start():
	viewer = load("res://main.tscn").instantiate()
	root.add_child(viewer)
	current_scene = viewer
	display = load("res://sf1000/tools/usb.gd").new()
	if display.start(ProjectSettings.globalize_path("res://build/sf1000.exe")):
		print("SF1000 USB enabled. Telemetry starts when you drive.")
		process_frame.connect(sample)
	else:
		push_warning("Could not start SF1000 USB helper. Driving continues.")


func sample():
	display.poll()
	if not display.failed:
		display.update(viewer.drive if is_instance_valid(viewer) else null, Time.get_ticks_usec())


func _finalize():
	if display:
		display.stop()
