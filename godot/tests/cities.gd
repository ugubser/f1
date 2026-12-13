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
	for key in [9606, 9598, 9507, 9488, 9673, 11245]:
		viewer.act("venue")
		var name: String = viewer.venue.slug
		check(race.circuit == key and viewer.screens.venue == key, "Wrong venue")
		check(viewer.presets.size() == (10 if key == 11245 else 11), "Missing lenses")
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
				for kind in ["Flags", "Sea", "Fans"]:
					if item.name.begins_with(kind):
						kinds[kind] = true
			check("Flags" in kinds and "Sea" in kinds, "Missing animation in " + name)
			if key in [9488, 9673, 11245]:
				check(
					"Fans" in kinds and not viewer.scenery.leaves.is_empty(),
					"Missing crowd or wind"
				)
				check(
					viewer.landmarks.size() == (14 if key == 9488 else 16), "Missing turn markers"
				)
				viewer.scenery.present(4.5)
				var leaf: ShaderMaterial = viewer.scenery.leaves[0]
				check(leaf.get_shader_parameter("scene_seconds") == 4.5, "Incorrect wind clock")
				viewer.scenery.set_enabled(false)
				check(not leaf.get_shader_parameter("moving"), "Wind remained enabled")
				viewer.scenery.set_enabled(true)
				# KEEP_WIDTH matches the horizontal lens in the 16:9 Blender still.
				var lens: Dictionary = viewer.presets[5]
				var wide := tan(deg_to_rad(lens.fov) * .5)
				for pt in viewer.path:
					var local: Vector3 = lens.pose.affine_inverse() * pt
					if absf(local.x) > -local.z * wide or absf(local.y) > -local.z * wide * .5625:
						check(false, "Aerial camera crops the circuit")
						break
		var road = race.road
		check(race.shots.size() == road.line.size(), "Missing shots")
		if key == 11245:
			check(
				road.main_size == 5448 and road.line.size() == road.main_size,
				"Invented 2026 pit lane"
			)
			check(viewer.venue.title == "SHANGHAI 2026", "Wrong title for the second survey")
			name += "-2026"
		else:
			check(road.line.size() > viewer.path.size() + 650, "Missing pit")
		if key == 9673:
			check(road.main_size == 5375 and road.line.size() == 6221, "Incomplete Shanghai survey")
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
		var expected := 19 if key == 9488 else 20
		check(
			race.models.size() == expected and race.vehicle.axles.size() == expected,
			"Incomplete field"
		)
		check(
			(
				race.models.has(50) == (key == 9598)
				and race.models.has(43) == (key in [9606, 9598])
				and race.models.has(2) == (key in [9507, 9673, 11245])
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
