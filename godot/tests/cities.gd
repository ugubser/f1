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
	var file := OS.get_cmdline_user_args()[0].path_join(title + ".jpg")
	check(root.get_texture().get_image().save_jpg(file, .94) == OK, "Failed capture " + title)


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_quality(3)
	var race = viewer.race
	viewer.act("venue")
	for key in [9606, 9598, 9507]:
		viewer.act("venue")
		var name: String = viewer.venue.slug
		check(race.circuit == key and viewer.screens.venue == key, "Wrong venue")
		check(viewer.presets.size() == 11, "Missing lenses")
		check(
			viewer.scenery.tunnel.is_empty() and viewer.camera.attributes == null,
			"Tunnel exposure retained"
		)
		check(viewer.env.glow_enabled == (key == 9606), "Lighting leaked")
		if key == 9606:
			var wheel = viewer.scenery.attraction
			check(wheel.cabins.size() == 28 and wheel.rim.size() > 0, "Incomplete Flyer")
			var pod: Node3D = wheel.cabins.keys()[0]
			wheel.present(450.)
			check(pod.position.length() > 98. and pod.basis == Basis.IDENTITY, "Cabin motion")
			wheel.present(0.)
			check(pod.position.is_zero_approx(), "Flyer drift")
			check(viewer.lights.get_child_count() > 240, "No floodlights")
		else:
			check(
				viewer.lights.get_child_count() == 0 and not viewer.scenery.attraction,
				"Retained night scenery"
			)
			var kinds := {}
			for item in viewer.scenery.batches:
				for kind in ["Flags", "Sea"]:
					if item.name.begins_with(kind):
						kinds[kind] = true
			check("Flags" in kinds and "Sea" in kinds, "Missing animation in " + name)
		var road = race.road
		check(
			road.line.size() > viewer.path.size() + 650 and race.shots.size() == road.line.size(),
			"Missing pit or shots"
		)
		viewer.hud.visible = true
		await capture(name + "-hud")
		viewer.hud.visible = false
		for i in viewer.presets.size():
			viewer.select_view(i)
			await capture(name + "-%02d" % i)
		for marker in viewer.landmarks:
			viewer.seek(marker[0])
			await capture(name + "-lap%d" % marker[0])
		race.build_models()
		check(race.models.size() == 20 and race.vehicle.axles.size() == 20, "Incomplete field")
		check(
			(
				race.models.has(50) == (key == 9598)
				and race.models.has(43) == (key != 9507)
				and race.models.has(3)
			),
			"Wrong roster"
		)
		for car in race.models.values():
			var paint = car.material_override
			check(paint.get_shader_parameter("night") == viewer.venue.night, "Wrong reflections")
			check(paint.get_shader_parameter("decals").get_width() == 4096, "Missing livery")
		for i in road.line.size():
			var hit: float = race.vehicle.surface_distance(
				road.line[i] + Vector3.UP * .5, Vector3.DOWN
			)
			if absf(hit - .5) >= .09:
				check(false, "%s road contact lost at %d, depth %.3f" % [name, i, hit])
				break
		print(name, " checked ", road.line.size(), " m")
	viewer.load_city(9523)
	check(
		race.circuit == 9523 and viewer.scenery.tunnel.size() > 300, "Cycle did not restore Monaco"
	)
	print("City checks completed, failures = ", failures)
	quit(1 if failures else 0)
