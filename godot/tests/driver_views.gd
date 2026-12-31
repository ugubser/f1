extends SceneTree
## Check the live Drive rig, joystick routing and saved shots. With
## F1_GP_CAPTURE, exercise real hit targets and check the reflected pixels.
const Rig = preload("res://drive/driver_camera.gd")
const Controls = preload("res://drive/controls.gd")
const Views = preload("res://drive/driver_views.gd")
const Vehicle = preload("res://replay/vehicle.gd")
var viewer
var drive
var views: Views
var failures := 0
var checks := 0
var capture := OS.get_environment("F1_GP_CAPTURE")
var path := "user://g46-%d.cfg" % OS.get_process_id()


func _initialize():
	run.call_deferred()


func check(ok: bool, why: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(why)


func key(code: Key, down := true, shift := false):
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = down
	event.shift_pressed = shift
	viewer._unhandled_input(event)


func button(id: int, index: int, down := true):
	var event := InputEventJoypadButton.new()
	event.device = id
	event.button_index = index
	event.pressed = down
	viewer._unhandled_input(event)


func choose(id: String):
	if not capture:
		drive.action(id)
		return
	await RenderingServer.frame_post_draw
	check(drive.panel.buttons.has(id), "Missing button " + id)
	if not drive.panel.buttons.has(id):
		return
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.position = drive.panel.buttons[id].get_center()
	click.pressed = true
	viewer._unhandled_input(click)
	click.pressed = false
	viewer._unhandled_input(click)


func shot(label: String):
	if capture:
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.save_png(capture.path_join(label + ".png")) == OK, "Capture " + label)


func geometry():
	var rig := Rig.new()
	var camera: Camera3D = viewer.camera
	var body: Transform3D = drive.model.transform
	rig.restore({"lens": "bad", "height": NAN, "gap": -1, "mirrors": 3, "damping": INF})
	check(rig.snapshot() == Rig.new().snapshot(), "Invalid rig input")
	for aspect in [1., 1.6, 16. / 9., 2.4, 3.55]:
		for angle in [40., 49., 65., 80.]:
			var f := Rig.lens(angle, aspect)
			check(
				absf(rad_to_deg(2. * atan(tan(deg_to_rad(f) * .5) / aspect)) - angle) < .001,
				"Vertical framing changed on resize"
			)
	rig.settings.damping = 0
	rig.frame(camera, body, 0., 1.6, false)
	var fixed := camera.transform
	Vehicle.follow(camera, body, false)
	check(
		(
			fixed.origin.distance_to(camera.position) < .001
			and fixed.basis.z.distance_to(camera.basis.z) < .001
		),
		"Classic chase drift"
	)
	var spread := []
	for rate in [30, 60, 120]:
		rig.restore({})
		var peak := 0.
		for i in rate + 1:
			var t: float = float(i) / rate
			var pose := Transform3D(
				Basis(Vector3.UP, -3.09 - .28 * t), Vector3(0., .1 * sin(50. * t), t * 22.)
			)
			rig.frame(camera, pose, t, 1.6, false)
			peak = maxf(peak, absf(rig.elevation))
			check(absf(angle_difference(rig.heading, 3.09 + .28 * t)) < .04, "Yaw wrap or lag")
		check(peak < .054, "No heave filtering")
		spread.append(rig.heading)
		rig.cut()
		rig.frame(camera, body, 1.01, 1.6, false)
		check(absf(rig.elevation - body.origin.y) < .00001, "Stale chase after cut")
	check(absf(spread.max() - spread.min()) < .005, "Frame-rate sensitive chase")
	drive.frame_camera()


func joystick():
	var c: Controls = drive.controls
	c.device = 7
	c.copilot = true
	c.identity = "test-stick"
	c.binding = Controls.Bindings.new(true)
	c.binding.use_copilot_preset(false)
	views.action("bind")
	button(8, 5)
	check(views.binding and views.rear_button() == -1, "Other controller changed button")
	for reserved in [6, 16]:
		button(7, reserved)
		check(views.binding and views.rear_button() == -1, "Stole brake or reverse")
	button(7, 5)
	check(not views.binding and views.rear_button() == 5, "Rear button assignment")
	await shot("binding")
	button(7, 5)
	check(views.rear, "Stick look")
	key(KEY_Q)
	button(7, 5, false)
	check(views.rear, "Releasing one button cancelled the other")
	key(KEY_Q, false)
	check(not views.rear, "Stuck rear look")
	c.binding.brake = 5
	check(views.rear_button() == -1, "New brake conflicts with camera")
	c.binding.brake = 6
	button(7, 5)
	drive._connection_changed(7, false)
	check(drive.paused and not views.editing and not views.rear, "Disconnect while looking")
	c.select(-1)


func mirror_pixels():
	if not capture:
		return
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	var mirror := views.mirror
	var raw := mirror.get_texture().get_image()
	check(mirror.find_world_3d() == root.find_world_3d(), "World lost")
	# UPDATE_ONCE is consumed in RenderingServer. Test the actual pixels
	# instead of the viewport's cached value for the last requested mode.
	var original := mirror.eye.transform
	mirror.eye.rotate_y(PI)
	await RenderingServer.frame_post_draw
	check(mirror.get_texture().get_image().get_data() == raw.get_data(), "Static mirror updates")
	mirror.eye.transform = original
	var delta := 0.
	var opposite := 0.
	# Sample the actual output pixels even with window stretch or extra
	# width. Compare the centre of each pixel with its point in the texture.
	var canvas: Transform2D = drive.panel.get_viewport_transform()
	var logical := canvas.affine_inverse()
	var origin := Vector2((drive.panel.size.x - 448.) * .5, 34.)
	for i in range(10, 438, 3):
		for j in range(4, 80, 3):
			var sample := Vector2i(canvas * (origin + Vector2(i + .5, j + .5)))
			var pos := logical * (Vector2(sample) + Vector2(.5, .5)) - origin
			var x := int(pos.x * raw.get_width() / 448.)
			var y := int(pos.y * raw.get_height() / 84.)
			var screen := frame.get_pixelv(sample)
			delta += absf(screen.v - raw.get_pixel(raw.get_width() - x - 1, y).v)
			opposite += absf(screen.v - raw.get_pixel(x, y).v)
	check(delta < .45 * opposite, "Mirror reflection swapped or empty")
	print("Reflected image error vs unflipped • %.3f" % (delta / maxf(.001, opposite)))


func preview():
	var parked: Transform3D = drive.model.transform
	await choose("views")
	check(views.editing and drive.paused, "Cannot open driver views")
	await choose("pod")
	var eye := Rig.Pod.mount(drive.track.id)
	var expected := parked * Vector3(eye.x, eye.y, 0.)
	check(views.rig.pod and drive.onboard, "Cockpit not active")
	check(viewer.camera.position.is_equal_approx(expected), "Unmatched TV mount")
	await choose("mark/1")
	await choose("add/1")
	await choose("store/0")
	var pod: Transform3D = viewer.camera.transform
	await shot("tv-pod")
	await choose("chase")
	key(KEY_1)
	check(views.rig.pod and pod == viewer.camera.transform, "Lost TV mount")
	key(KEY_Q)
	check(views.rear and viewer.camera.basis.z.dot(drive.model.basis.x) > .99, "TV rear look")
	key(KEY_Q, false)
	check(pod == viewer.camera.transform, "Lost TV pose after rear look")
	await choose("reset_view")
	key(KEY_C, true, true)
	check(not views.rig.pod, "Shift+C still in TV view")
	await choose("onboard")
	await choose("mark/1")
	await choose("subtract/0")
	key(KEY_DOWN)
	key(KEY_RIGHT)
	check(views.rig.settings.height == 114 and views.rig.settings.lens == 64, "Steppers")
	await choose("store/0")
	var saved: Transform3D = viewer.camera.transform
	check(views.bookmark(0).marker.z == drive.track.marks[1][0], "First preview not saved")
	await shot("boards")
	await mirror_pixels()
	await choose("mirror/2")
	await choose("mark/2")
	key(KEY_2, true, true)
	await shot("kerbs")
	await choose("mark/3")
	await choose("chase")
	await choose("store/2")
	await shot("ascari" if drive.track.id == Rig.Pod.Venues.MONZA else "last-marker")
	await choose("load/0")
	check(saved.is_equal_approx(viewer.camera.transform) and views.rig.mirrors == 1, "Recall")
	key(KEY_H)
	check(views.hidden and not views.show_mirror(), "Clean preview")
	await shot("clean")
	key(KEY_ESCAPE)
	check(views.editing and not views.hidden, "Lost editor after preview")
	for i in 4:
		views.rig.adjust(i, -1000)
	drive.frame_camera()
	await shot("low")
	for i in 4:
		views.rig.adjust(i, 1000)
	drive.frame_camera()
	await shot("high")
	await choose("reset_view")
	check(views.rig.settings == Rig.new().settings, "Reset")
	key(KEY_1)
	key(KEY_SPACE)
	key(KEY_R)
	check(views.editing and not drive.started, "Escaped editor")
	await choose("views")
	check(not views.editing and drive.paused and parked == drive.model.transform, "Preview leaked")
	check(drive.car.running_time == 0. and not viewer.race.api.active, "Preview started driving")


func moving():
	key(KEY_ENTER)
	key(KEY_C, true, true)
	check(views.rig.pod and not drive.paused, "No TV pod while driving")
	key(KEY_C, true, true)
	check(not views.rig.pod and drive.onboard, "Lost previous view")
	for i in 760:
		drive.advance(1. / 60., Vector3(0., 1., 0.), false)
	var time: float = drive.car.running_time
	var player: Transform3D = drive.model.transform
	var front: Transform3D = viewer.camera.transform
	key(KEY_Q)
	check(views.rear and not views.show_mirror(), "Rear look or mirror suppression")
	check(viewer.camera.basis.z.dot(player.basis.x) > .99, "Wrong rear orientation")
	drive.panel.queue_redraw()
	await shot("rear")
	key(KEY_Q, false)
	check(front == viewer.camera.transform, "Rear release")
	key(KEY_I)
	check(views.rig.mirrors == 2, "Split")
	key(KEY_I)
	check(views.rig.mirrors == 0 and not views.show_mirror(), "Disable mirrors")
	key(KEY_I)
	key(KEY_V)
	key(KEY_2)
	check(views.editing and drive.paused and drive.model.transform != player, "Moving viewfinder")
	for i in 15:
		drive.update(.1)
	check(time == drive.car.running_time and player == drive.car.pose(), "Advanced during preview")
	key(KEY_V)
	check(drive.paused and drive.model.transform == player, "Teleported after preview")
	key(KEY_SPACE)
	key(KEY_Q)
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	check(not views.rear and drive.paused, "Lost release after focus out")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	key(KEY_V)
	await joystick()


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = path
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	viewer.open_drive()
	drive = viewer.drive
	drive.action("start/solo")
	views = drive.views
	drive.controls.select(-1)
	var circuit: int = drive.track.id
	var section := "cameras" if circuit == Rig.Pod.Venues.MONZA else "cameras-%d" % circuit
	var marks: Array = drive.track.marks
	if circuit == Rig.Pod.Venues.MONZA:
		check(marks[1][0] == 690 and marks[3][0] == 3894, "Monza preview anchors moved")
	check(views.bookmarks == section, "Camera slots shared between circuits")
	var file: String = drive.controls.file
	drive.controls.config.set_value("unrelated", "calibration", {"axis": 2})
	geometry()
	await shot("setup")
	await preview()
	await moving()
	var old = views.mirror
	viewer.open_session(-1)
	await process_frame
	await process_frame
	check(not is_instance_valid(old), "Rear viewport leaked into Tour")
	viewer.open_drive()
	drive = viewer.drive
	views = drive.views
	check(drive.track.id == circuit, "Re-entered Drive at a different circuit")
	check(views.rig.mirrors == 2 and views.rig.onboard, "Lost active camera")
	check(
		views.bookmark(0).marker.z == marks[1][0] and views.bookmark(2).marker.z == marks[3][0],
		"Saved camera positions did not survive re-entry"
	)
	check(
		drive.controls.config.get_value("unrelated", "calibration", {}) == {"axis": 2},
		"Unrelated config lost"
	)
	for malformed in [
		false, {"marker": Vector4.ZERO}, {"marker": Vector4(1., 1., NAN, .3), "rig": {}}
	]:
		drive.controls.config.set_value(section, "C", malformed)
		check(views.bookmark(2).is_empty(), "Corrupt shot loaded")
	drive.change_mode("trial")
	key(KEY_ENTER)
	key(KEY_V)
	check(views.editing and drive.trial.countdown == 3., "Trial viewfinder")
	key(KEY_V)
	drive.change_mode("corner")
	key(KEY_ENTER)
	key(KEY_V)
	check(views.editing and drive.practice.countdown > 0., "Section viewfinder")
	key(KEY_V)
	viewer.open_session(-1)
	viewer.queue_free()
	await process_frame
	for name in [file, path]:
		if FileAccess.file_exists(name):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(name))
	print("Driver view checks • ", checks, " • failures = ", failures)
	quit(int(failures > 0))
