extends SceneTree
## Offline catalogue audit. Set F1_GP_CAPTURE to save a matched TV-pod
## frame for every seat and exercise the same car from two cameras at once.
const V = preload("res://venues.gd")
const Vehicle = preload("res://replay/vehicle.gd")
const Pod = preload("res://visuals/tv_pod.gd")
var capture := OS.get_environment("F1_GP_CAPTURE")
var viewer
var race
var failures := 0
var checks := 0
var count := 0


func _initialize():
	run.call_deferred()


func check(ok: bool, message: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(message)


func check_entry(entry: String, data: Dictionary):
	var lineup := {}
	var year := int(entry.get_slice("/", 0))
	for n in data.numbers:
		lineup[int(n)] = {"teamName": entry.get_slice("/", 1)}
	race.build_models(lineup, year)
	var shell: Mesh
	for n in lineup:
		var car: Vehicle.Body = race.models[n]
		var kit := car.kit
		var label := "%s-%d" % [data.chassis, n]
		count += 1
		check(kit != null, label + " missing close-up")
		if not kit:
			continue
		var body: MeshInstance3D = kit.root.get_node("Shell")
		check(kit.baseline == car.mesh and body.mesh == kit.cutaway, label + " body")
		check(body.material_override == car.material_override, label + " instance paint")
		check(not shell or shell == kit.cutaway, label + " duplicate shared shell")
		shell = kit.cutaway
		check(
			car.mesh.surface_get_array_index_len(0) > shell.surface_get_array_index_len(0),
			label + " original cockpit still present"
		)
		for part in kit.parts + kit.blades + [body]:
			check(part.get_node(part.visibility_parent) == car, label + " orphan visibility parent")
		var atlas: Texture2D = kit.parts[0].material_override.get_shader_parameter("enamel")
		var slot: int = data.numbers.find(float(n))
		check(atlas and atlas.get_width() == 2048, label + " texture")
		if label == "4-81-4":
			check(atlas.resource_path.ends_with("papaya.png"), "Missing Monza special")
			slot = -1
		else:
			check(atlas.resource_path == "res://art/cockpit/%s.png" % data.chassis, label)
		car.transform = race.road.at_station(715)
		car.show()
		var rubber := Color("ffdc20")
		race.vehicle.animate_wheels(car, 30., 0., .037, rubber, true, 715., 50.)
		Vehicle.water(car, .7)
		for part in kit.parts:
			var mat: ShaderMaterial = part.material_override
			check(mat.get_shader_parameter("seat") == slot, label + " incorrect number")
			check(mat.get_shader_parameter("stale"), label + " missing stale state")
			check(is_equal_approx(mat.get_shader_parameter("body_water"), .7), label + " rain")
		check(
			kit.blades[0].material_override.get_shader_parameter("compound") == rubber,
			label + " tyre"
		)
		check(absf(kit.parts[2].rotation.x) > .1, label + " steering")
		Vehicle.water(car, 0.)
		race.vehicle.animate_wheels(car, 715., 0., 0., rubber, false, 715., 66.)
		if capture:
			var camera: Camera3D = viewer.tour_camera
			race.track(camera, car, "pod", 0)
			viewer.scenery.expose(camera)
			for frame in 3:
				await RenderingServer.frame_post_draw
			var shot := root.get_texture().get_image()
			check(shot.save_jpg(capture.path_join(label + ".jpg"), .97) == OK, "Capture " + label)
			if label == "16-55-16":
				await check_distances(car)
		car.hide()


func check_distances(car: Vehicle.Body):
	# Both panes render the same model. Hiding the near shell must only
	# change the near camera. No per-frame camera may own the model's LOD.
	var ports: Array = viewer.screens.ports
	for i in 2:
		ports[i].size = Vector2i(576, 324)
		ports[i].render_target_update_mode = SubViewport.UPDATE_ALWAYS
		var camera: Camera3D = viewer.screens.cameras[i]
		var distance := 12. if i == 0 else 76.
		camera.position = car.transform * Vector3(distance, distance * .19, distance * .15)
		camera.look_at(car.position + car.basis.y * .5, car.basis.y)
		camera.fov = rad_to_deg(2. * atan(2.55 / distance))
		camera.current = true
	var previous := []
	for pass_index in 2:
		car.kit.root.visible = pass_index == 0
		for frame in 5:
			await RenderingServer.frame_post_draw
		for i in 2:
			var image: Image = ports[i].get_texture().get_image()
			image.save_jpg(capture.path_join("distance-%d-%d.jpg" % [i, pass_index]), .98)
			if pass_index == 0:
				previous.append(image)
			else:
				var error: float = image.compute_image_metrics(previous[i], false).mean
				check(
					error > .005 if i == 0 else error < .002, "Visibility pane %d: %f" % [i, error]
				)
	car.kit.root.show()
	for i in 2:
		ports[i].render_target_update_mode = SubViewport.UPDATE_DISABLED


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.hud.hide()
	viewer.set_quality(3)
	viewer.load_city(V.MONZA)
	race = viewer.race
	Engine.max_fps = 0
	for entry in race.catalog:
		await check_entry(entry, race.catalog[entry])
	check(count == 96 and race.catalog.size() == 41, "Incomplete team/seat audit")
	race.build_models({99: {"teamName": "Unknown", "color": "ff5555"}}, 2025)
	check(not race.models[99].kit, "Unknown entry gained another driver's markings")
	viewer.free()
	await process_frame
	print("Cockpit checks • %d seats • %d checks • failures = %d" % [count, checks, failures])
	quit(1 if failures else 0)
