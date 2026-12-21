extends SceneTree
## Run with -- --visual-study. On a GPU, set F1_GP_CAPTURE for the paired
## stills, a round-trip image check and the braking board contrast test.
const Takes = preload("res://benchmark/takes.gd")
const Review = preload("res://benchmark/study.gd")
const Vehicle = preload("res://replay/vehicle.gd")
const RIGS := ["pod", "drive", "chase"]
var viewer
var study: Review
var checks := 0
var failures := 0
var samples := 0
var capture := OS.get_environment("F1_GP_CAPTURE")


func _initialize():
	run.call_deferred()


func check(ok: bool, reason: String):
	checks += 1
	if not ok:
		failures += 1
		printerr("FAIL • ", reason)


func press(key: Key, shift := false):
	var event := InputEventKey.new()
	event.keycode = key
	event.shift_pressed = shift
	event.pressed = true
	root.push_input(event, true)
	event.pressed = false
	root.push_input(event, true)


func click(point: Vector2):
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = point
	event.pressed = true
	root.push_input(event, true)
	event.pressed = false
	root.push_input(event, true)


func controls():
	check(viewer.preferences.is_empty() and viewer.screens.file.is_empty(), "Profile isolation")
	check(not viewer.race.api.active and not viewer.drive, "Offline, no Drive session")
	check(not viewer.hud.visible and not viewer.is_processing(), "Single clock and HUD")
	check(study.playing and study.proposed and study.angle == 0, "Initial state")
	press(KEY_F)
	check(not study.playing and study.time == 14., "Key frame")
	press(KEY_TAB)
	check(not study.proposed and study.time == 14., "Tab holds time")
	press(KEY_RIGHT)
	check(is_equal_approx(study.time, 14.02), "Frame advance")
	press(KEY_LEFT, true)
	check(is_equal_approx(study.time, 13.52), "Half-second rewind")
	var dry := study.camera.transform
	var sunlight: float = viewer.sun.light_energy
	var asphalt := study.finish.original
	press(KEY_2)
	check(study.index == 1 and study.rain != null, "Select rain")
	check(study.camera.transform.is_equal_approx(dry), "Weather cut preserves pose")
	check(study.rain.saved != viewer.env and study.rain.lens.visible, "Rain on lens")
	press(KEY_C)
	press(KEY_C)
	check(study.angle == 2 and not study.rain.lens.visible, "Chase is clear")
	press(KEY_C)
	press(KEY_B)
	check(study.proposed and study.rain.lens.visible, "Return to wet lens")
	press(KEY_1)
	check(study.rain == null and study.finish.original == asphalt, "Dry asphalt restored")
	check(is_equal_approx(sunlight, viewer.sun.light_energy), "Daylight restored")
	check(study.camera.transform.is_equal_approx(dry), "Dry coordinates restored")
	press(KEY_A)
	press(KEY_G)
	check(not study.proposed and viewer.profile == 2, "Balanced")
	press(KEY_G)
	check(viewer.profile == 3, "High")
	press(KEY_H)
	check(not study.ui.visible, "Hide UI")
	press(KEY_H)
	press(KEY_SPACE)
	study.seek(study.shot.end - .01)
	study._process(.03)
	check(is_equal_approx(study.time, study.shot.start + .02), "Loop carries frame remainder")
	press(KEY_SPACE)
	press(KEY_LEFT, true)
	check(study.time == study.shot.start, "Clamp at beginning")
	press(KEY_B)
	if capture:
		await RenderingServer.frame_post_draw
		var bar: Rect2 = study.ui.buttons.seek
		click(bar.get_center())
		check(is_equal_approx(study.time, 14.4), "Timeline hit target")
		click(study.ui.buttons.before.get_center())
		check(not study.proposed, "Current hit target")
		click(study.ui.buttons.after.get_center())
		check(study.proposed, "Trial hit target")
	study.ui.hide()


func sweep():
	var take := study.shot
	var count := roundi((take.end - take.start) / Review.FRAME)
	var last := Transform3D()
	var previous_step := 0.
	var last_station := -1.
	var ground := 0.
	var turn := 0.
	var jerk := 0.
	var slip := 0.
	var car := study.car
	var vehicle: Vehicle = viewer.race.vehicle
	var wheels: Array = vehicle.axles[car]
	check(wheels.size() == 4, "Four articulated wheels")
	for j in range(count + 1):
		var t := take.start + Review.FRAME * j
		study.seek(t)
		var s := take.station(t)
		check(s > last_station and s < viewer.race.road.main_size, "Station %.2f" % t)
		last_station = s
		var m := car.transform
		if j > 0:
			var motion := m.origin - last.origin
			var step := motion.length()
			check(step > .1 and step < 2., "Body step %.2f" % t)
			var rot := last.basis.get_rotation_quaternion().angle_to(
				m.basis.get_rotation_quaternion()
			)
			turn = maxf(turn, rad_to_deg(rot))
			slip = maxf(slip, rad_to_deg(motion.angle_to(m.basis.x)))
			if j > 1:
				jerk = maxf(jerk, absf(step - previous_step) / Review.FRAME)
			previous_step = step
		for axle in wheels:
			var center: Vector3 = m * axle.pivot.position
			var d := vehicle.surface_distance(center, -m.basis.y, Vehicle.RADIUS)
			ground = maxf(ground, absf(d - Vehicle.RADIUS))
		last = m
		samples += 1
	check(ground < .01, "Tyre clearance")
	check(turn < 3. and slip < 5., "Heading follows travel")
	check(jerk < 1.25, "Continuous speed")
	print(
		(
			"%s • %d poses • step %.2f° • contact error %.4f m"
			% [take.spec.title, count + 1, turn, ground]
		)
	)


func pose() -> Array:
	var lens: Camera3D = study.camera
	var exposure := lens.attributes.exposure_multiplier if lens.attributes else 1.
	var water := study.rain.depth if study.rain else null
	return [
		study.time,
		study.car.transform,
		lens.transform,
		lens.fov,
		lens.near,
		lens.far,
		exposure,
		viewer.env.tonemap_exposure,
		viewer.profile,
		water,
		study.rain.lens_time if study.rain else 0.,
		study.car.get_node("FrontR").transform
	]


func frame(stem: String) -> Image:
	for i in 5:
		await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	if stem:
		check(img.save_png(capture.path_join(stem + ".png")) == OK, "Write " + stem)
	return img


func difference(a: Image, b: Image) -> float:
	var total := 0.
	var count := 0
	for y in range(3, a.get_height(), 9):
		for x in range(3, a.get_width(), 9):
			total += absf(a.get_pixel(x, y).get_luminance() - b.get_pixel(x, y).get_luminance())
			count += 1
	return 255. * total / count


func compare(angle: int):
	study.change_view(angle)
	study.act("still")
	var key := "take%02d-%s" % [study.index + 1, RIGS[angle]]
	study.compare(false)
	var start := pose()
	var kit := study.finish.kit
	var light := study.finish.light
	var road: MeshInstance3D = study.finish.batches[0]
	check(study.car.mesh == kit.baseline and not kit.root.visible, key + " original car")
	check(road.material_override == study.finish.original, key + " original pavement")
	var a: Image
	var b: Image
	if capture:
		a = await frame(key + "-A")
	study.compare(true)
	check(pose() == start, key + " identical time, pose, projection, exposure and weather")
	check(study.car.mesh == kit.cutaway and kit.root.visible, key + " trial car")
	check(road.material_override == study.finish.pavement, key + " trial pavement")
	check(kit.blades[0].is_visible_in_tree() and kit.blades[1].is_visible_in_tree(), "Front blades")
	if capture:
		b = await frame(key + "-B")
	study.seek(study.shot.start)
	study.compare(false)
	study.act("still")
	check(pose() == start, key + " exact seek after A/B")
	check(viewer.world.environment == light.original, key + " original environment")
	check(viewer.sun.basis.is_equal_approx(light.sun_basis), key + " original sun")
	check(
		not kit.blades[0].visible and not study.finish.trackside.visible, key + " no trial geometry"
	)
	if capture:
		var after := await frame("")
		var change := difference(a, b)
		var residual := difference(a, after)
		print("%s • A/B %.3f • returned A %.3f" % [key, change, residual])
		check(change > .45, key + " visible change")
		check(residual < .75 and residual < change * .25, key + " restored image")
	study.compare(true)


func marker(tile: String, time: float):
	study.seek(time)
	var pair: Array = study.finish.trackside.markers[tile]
	var img := await frame("")
	var scale := Vector2(img.get_size()) / root.get_visible_rect().size
	var a := study.camera.unproject_position(pair[0]) * scale
	var b := study.camera.unproject_position(pair[1]) * scale
	var box := Rect2i(Rect2(a, b - a).abs())
	check(Rect2i(Vector2i.ZERO, img.get_size()).encloses(box), tile + " visible")
	check(box.size.y >= floori(img.get_height() / 99.), tile + " height")
	var low := 1.
	var high := 0.
	for y in range(box.position.y + 1, box.end.y - 1):
		for x in range(box.position.x + 1, box.end.x - 1):
			var y_value := img.get_pixel(x, y).get_luminance()
			low = minf(low, y_value)
			high = maxf(high, y_value)
	print(
		(
			"%s • %s • %s • %s px • contrast %.2f"
			% [study.index, RIGS[study.angle], tile, box.size, high - low]
		)
	)
	check(high - low > .25, tile + " numeral contrast")


func run():
	if not "--visual-study" in OS.get_cmdline_user_args():
		printerr("Use -- --visual-study")
		quit(2)
		return
	viewer = load("res://main.tscn").instantiate()
	root.add_child(viewer)
	study = viewer.get_node("VisualReview")
	await controls()
	for i in Takes.TAKES.size():
		press(KEY_1 + i)
		check(study.index == i and viewer.race.circuit == study.shot.spec.venue, "Shot selection")
		check(not viewer.race.api.active and not viewer.drive, "Remains offline")
		check(not study.finish.batches.is_empty(), "Road batches")
		check(study.finish.kit.baseline.get_surface_count() == 1, "Chassis shape")
		sweep()
		for j in RIGS.size():
			await compare(j)
			if capture and i < 2 and j < 2:
				await marker("distance", 13.4)
				await marker("hundred", 14.)
	press(KEY_BRACKETRIGHT)
	check(study.index == 0 and study.rain == null, "Wrap to dry Monza")
	press(KEY_BRACKETLEFT)
	check(study.index == 6 and viewer.race.circuit == Takes.SINGAPORE, "Wrap to the pit straight")
	check(viewer.preferences.is_empty() and viewer.screens.file.is_empty(), "No profile on reload")
	if capture:
		study.change_view(0)
		study.ui.show()
		await frame("controls")
	viewer.free()
	await process_frame
	print("Visual study • %d poses • %d checks • failures = %d" % [samples, checks, failures])
	quit(int(failures != 0))
