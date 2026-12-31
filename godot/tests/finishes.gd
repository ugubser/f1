extends SceneTree
## Verify the installed finish, including switches of year and of time of day.
## Run headless for the material graph or with Vulkan for texture readback.
const V = preload("res://venues.gd")
const Surface = preload("res://visuals/surface.gd")
const Pod = preload("res://visuals/tv_pod.gd")
var viewer
var failures := 0
var checks := 0
var styles := {}
var venues := {}
var editions := 0


func _initialize():
	run.call_deferred()


func check(ok: bool, label: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(label)


func seam():
	# Moving the timing line around a closed, asymmetric circuit must not
	# shift braking and corner marks with respect to the physical ribbon.
	var ring := PackedVector3Array()
	for i in 768:
		var theta := TAU * i / 768.
		ring.append(Vector3(cos(theta) * 60., 8. * sin(theta), sin(theta) * 160.))
	var profile := Surface.profile(ring)
	var shifted := Surface.profile(ring.slice(343) + ring.slice(0, 343))
	var loads: Array[float] = []
	var lanes: Array[float] = []
	for i in ring.size():
		var row := profile.get_pixel(i, 0)
		check(row == shifted.get_pixel(posmod(i - 343, ring.size()), 0), "Seam at %d" % i)
		check(row.r == ring[i].x and row.g == ring[i].z, "Clipped road coordinates")
		loads.append(row.a)
		lanes.append(row.b)
	check(loads.min() < .5 and loads.max() > .9, "No distinction between bends and straights")
	check(lanes.min() < -.02 and lanes.max() > .02, "Corner entry and exit lost")


func materials(id: int, label: String):
	var night: bool = viewer.venue.night
	var prefix := "Boulevard" if night else "Surfaces"
	var material: ShaderMaterial
	var style := Surface.style(id)
	styles[style] = true
	check((style == Surface.Finish.BAKU) == (id == V.BAKU), label + " Baku material")
	check((style == Surface.Finish.MIAMI) == (id == V.MIAMI), label + " Miami material")
	check(
		viewer.sun.directional_shadow_blend_splits == (id in [V.BAKU, V.MIAMI]),
		label + " shadow leak"
	)
	for node in viewer.city.get_children():
		if node.name.begins_with(prefix):
			if not material:
				material = node.material_override
			check(node.material_override == material, label + " unshared pavement")
		elif node.name.begins_with("Turf"):
			var verge: ShaderMaterial = node.material_override
			check(verge.shader == Surface.VERGE, label + " missing turf")
			check(verge.get_shader_parameter("local_tint") == (id != V.MONZA), label + " tint")
			for key in ["grass", "grass_normal"]:
				check(verge.get_shader_parameter(key) is Texture2D, label + " " + key)
	for leaf in viewer.scenery.leaves:
		check(leaf.get_shader_parameter("detailed") == true, label + " classic foliage")
		check(leaf.get_shader_parameter("floodlit") == night, label + " wrong foliage light")
	check(material and material.get_shader_parameter("road_style") == style, label + " style")
	if not material:
		return
	for key in ["asphalt", "asphalt_normal", "asphalt_rough", "aggregate"]:
		check(material.get_shader_parameter(key) is Texture2D, label + " " + key)
	var ribbon: Texture2D = material.get_shader_parameter("road_profile")
	var physical: PackedVector3Array = viewer.path
	if id == V.SHANGHAI_2026:
		check(physical.size() == 5448, "Shanghai timing survey changed")
		physical = PackedVector3Array()
		for p in V.survey(V.SHANGHAI).path:
			physical.append(viewer.vec(p))
	check(ribbon and ribbon.get_width() == physical.size(), label + " physical station count")
	if ribbon and DisplayServer.get_name() != "headless":
		var pixels := ribbon.get_image()
		check(pixels.get_format() == Image.FORMAT_RGBAF, label + " texture precision")
		for i in range(0, physical.size(), 47):
			var row := pixels.get_pixel(i, 0)
			check(row.r == physical[i].x and row.g == physical[i].z, label + " profile drift")
			check(absf(row.b) <= .285 and row.a >= 0. and row.a <= 1., label + " wear range")


func edition(id: int, year: int):
	viewer.load_city(id, {}, year)
	editions += 1
	venues[viewer.venue.slug] = true
	var label := "%s %d" % [viewer.venue.slug, year]
	var local := id in [V.MONZA, V.MONACO, V.SINGAPORE]
	check(viewer.city.has_node("Roadside") == local, label + " misplaced local decorations")
	check(viewer.env == viewer.world.environment, label + " stale sky")
	check(is_equal_approx(viewer.env.ssao_detail, .63), label + " contact shading")
	check(viewer.env.glow_enabled == (viewer.venue.night or id == V.MONACO), label + " glow")
	materials(id, label)
	var race = viewer.race
	var papaya := 1 if year == 2026 else 4
	race.build_models({16: {"teamName": "Ferrari"}, papaya: {"teamName": "McLaren"}}, year)
	for number in [16, papaya]:
		var car = race.models[number]
		check(car.kit != null, label + " missing pod")
		if not car.kit:
			continue
		var trim: ShaderMaterial = car.kit.parts[0].material_override
		var special: bool = (
			year == 2024
			and (
				(number == 16 and id == V.MONACO) or (number == 4 and id in [V.MONZA, V.SINGAPORE])
			)
		)
		var enamel: Texture2D = trim.get_shader_parameter("enamel")
		check(
			enamel.resource_path.begins_with("res://benchmark/art/") == special,
			label + " meeting art"
		)
		check(trim.get_shader_parameter("night") == viewer.venue.night, label + " car light")
		car.transform = race.road.at_station(15)
		race.track(viewer.tour_camera, car, "pod", 0)
		var mount := Pod.mount(id)
		var local_eye: Vector3 = car.transform.affine_inverse() * viewer.tour_camera.position
		check(local_eye.distance_to(Vector3(mount.x, mount.y, 0.)) < .001, label + " camera")
		check(viewer.screens.venue == id, label + " stale screen venue")


func run():
	seam()
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.hud.hide()
	viewer.set_quality(3)
	Engine.max_fps = 0
	for id in V.RACES:
		edition(id, V.reference_year(id))
		if id == V.MEXICO:
			edition(id, 2023)
		if id == V.HUNGARORING:
			edition(id, 2025)
		await process_frame
	check(venues.size() == 26 and editions == 29, "Incomplete circuit coverage")
	check(
		styles.size() == Surface.Finish.size() - 1 and not styles.has(Surface.Finish.ORIGINAL),
		"Unused road style"
	)
	viewer.free()
	await process_frame
	print("Finishes • %d editions • %d checks • failures = %d" % [editions, checks, failures])
	quit(int(failures != 0))
