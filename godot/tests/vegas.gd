extends SceneTree
## Optional capture directory after -- for a visual review on a graphics driver.
var failures := 0
var viewer


func _initialize():
	run.call_deferred()


func check(condition: bool, message: String):
	if not condition:
		push_error(message)
		failures += 1


func capture(title: String):
	if OS.get_cmdline_user_args().is_empty():
		return
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var file := OS.get_cmdline_user_args()[0].path_join(title + ".png")
	check(root.get_texture().get_image().save_png(file) == OK, "Failed capture " + title)


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.act("venue")
	viewer.set_quality(3)
	var race = viewer.race
	var road = race.road
	check(race.circuit == 9644 and viewer.path.size() == 6155, "Wrong venue")
	check(road.line.size() == 6831 and race.shots.size() == 6831, "Missing pit or cameras")
	check(viewer.lights.get_child_count() > 290 and viewer.env.glow_enabled, "No night lighting")
	check(viewer.scenery.tunnel.is_empty(), "Monaco exposure retained")
	var wheel = viewer.scenery.attraction
	check(wheel.cabins.size() == 28 and wheel.rim.size() > 0, "Incomplete High Roller")
	var cabin: Node3D = wheel.cabins.keys()[0]
	wheel.present(300.)
	check(cabin.position.length() > 75 and cabin.basis == Basis.IDENTITY, "Cabin tilt")
	wheel.present(0.)
	check(cabin.position.length() < 0.01, "Cabin drift")
	await capture("las-vegas")
	viewer.hud.visible = false
	for i in viewer.presets.size():
		viewer.select_view(i)
		await capture("lens%d" % i)
	for i in [32, 1750, 3620, 4340, 4520, 4630, 5600]:
		viewer.seek(i)
		await capture("lap%d" % i)
	viewer.seek(1920.)
	await process_frame
	await process_frame
	var phase: float = viewer.scenery.seconds
	viewer.seek(1930.)
	await process_frame
	await process_frame
	check(viewer.scenery.seconds != phase, "Scene time stuck")
	viewer.seek(1920.)
	await process_frame
	await process_frame
	check(viewer.scenery.seconds == phase, "Rewind drift")
	race.build_models()
	check(race.models.has(43) and race.models.has(30) and not race.models.has(2), "Vegas entries")
	check(race.models.size() == 20 and race.vehicle.axles.size() == 20, "Incomplete field")
	for n in race.models:
		var car = race.models[n]
		check(
			car.material_override.get_shader_parameter("decals").get_width() == 4096,
			"Low resolution"
		)
		check(car.get_node("FrontL").get_child_count() == 2, "Missing deflector")
	for i in road.line.size():
		var hit: float = race.vehicle.surface_distance(road.line[i] + Vector3.UP * .5, Vector3.DOWN)
		check(absf(hit - .5) < .09, "Lost road at %d" % i)
	viewer.load_city(race.MONACO)
	check(race.circuit == 9523 and viewer.path.size() == 3277, "Return to Monaco")
	check(race.models.is_empty() and not viewer.env.glow_enabled, "Vegas assets retained")
	check(
		viewer.scenery.tunnel.size() > 300 and viewer.lights.get_child_count() < 50, "Lighting leak"
	)
	print("Vegas checks completed, failures = ", failures)
	quit(1 if failures else 0)
