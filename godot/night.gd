extends RefCounted


## Shared floodlight banks, waterfront lighting and observation wheels.
static func lamp(view, point: Vector3, color: Color, energy: float, reach: float):
	var light := OmniLight3D.new()
	light.position = point
	light.light_color = color
	light.light_energy = energy
	light.omni_range = reach
	light.omni_attenuation = 0.78
	view.lights.add_child(light)


static func setup(view, animate: bool, data: Dictionary):
	var floodlit := data.has("lighting_pools")
	var bay: bool = view.race.circuit == view.Venues.SINGAPORE
	var corniche: bool = view.race.circuit == view.Venues.JEDDAH
	var env: Environment = view.env
	var sky := ShaderMaterial.new()
	sky.shader = preload("res://art/vegas/dusk.gdshader")
	sky.set_shader_parameter("bay", bay)
	sky.set_shader_parameter("floodlit", floodlit)
	env.sky.sky_material = sky
	env.ambient_light_color = Color("abb6e3")
	env.ambient_light_energy = 0.17
	env.tonemap_exposure = 1.22 if bay else 1.13
	env.tonemap_white = 4.0
	env.fog_light_color = Color("1f2c42") if bay else Color("614c69")
	env.fog_density = 0.000166 if bay else 0.000106
	env.glow_enabled = true
	env.glow_intensity = 0.64
	env.glow_strength = 0.86
	env.glow_hdr_threshold = 1.08
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	view.sun.light_color = Color("bbcfff")
	view.sun.light_energy = 0.16
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://art/vegas/night.gdshader")
	mat.set_shader_parameter("bay", bay)
	mat.set_shader_parameter("corniche", corniche)
	if not view.review:
		view.Surface.apply(mat, view.race.circuit, view.path)
	if floodlit:
		env.fog_light_color = Color("565870")
		env.fog_density = 0.00016
		env.ambient_light_color = Color("b9c3df")
		env.ambient_light_energy = 0.175
		env.tonemap_exposure = 1.18
		view.sun.light_energy = 0.115
		mat.set_shader_parameter("floodlit", true)
		var braking := PackedFloat32Array()
		for corner in data.landmarks:
			braking.append(float(corner[0]))
		assert(braking.size() <= 32)
		mat.set_shader_parameter("braking_count", braking.size())
		braking.resize(32)
		mat.set_shader_parameter("braking_points", braking)
	if corniche:
		# Keep the lights on the two shores legible from the long marina view.
		env.fog_light_color = Color("292b42")
		env.fog_density = 0.000093
		env.ambient_light_energy = 0.091
		env.tonemap_exposure = 1.09
		view.sun.light_energy = 0.045
	var surfaces := preload("res://art/fairmont/stone.tres")
	for key in ["asphalt", "asphalt_normal", "asphalt_rough", "gravel"]:
		mat.set_shader_parameter(key, surfaces.get_shader_parameter(key))
	var island: bool = view.race.circuit == view.Venues.ABUDHABI
	if island:
		mat.set_shader_parameter("island", true)
	if data.has("sakhir_tower"):
		mat.set_shader_parameter("tower_origin", view.vec(data.sakhir_tower))
		mat.set_shader_parameter("pond_level", data.pond_level)
	var palms := mat.duplicate()
	palms.set_shader_parameter("foliage", true)
	view.scenery.materials.append(palms)
	for item in view.city.get_children():
		# These batches carry their own UVs, opacity or local motion.
		# A blanket override turns the enamel into a solid white wall
		# and flexes grandstand rows as if they were palm fronds.
		if item.name.begins_with("Fence") or item.name.begins_with("Boards"):
			continue
		if (
			item.name.begins_with("Guest_")
			or item.name.begins_with("Leaf_")
			or item.name.begins_with("Gum_")
		):
			continue
		var foliage: bool = item is MultiMeshInstance3D and not item.name.begins_with("Static_")
		item.material_override = palms if foliage else mat
	# Observation wheels export their hub and axle in scene coordinates.
	if data.has("wheel"):
		var wheel: Array = data.wheel
		assert(wheel.size() == 2)
		var center: Vector3 = view.vec(wheel[0])
		var axis: Vector3 = view.vec(wheel[1]).normalized()
		var seconds := 1800.0
		if view.race.circuit == view.Venues.BAHRAIN:
			seconds = 138.0
		elif view.race.circuit == view.Venues.JEDDAH:
			seconds = 192.0
		view.scenery.attraction = ObservationWheel.new(view.city, center, axis, seconds)
	view.scenery.materials.append(mat)
	view.scenery.setup(view.city, animate, false, true)
	if floodlit:
		for pool in data.lighting_pools:
			var rgb := Color(pool[3], pool[4], pool[5]).linear_to_srgb()
			lamp(view, Vector3(pool[0], pool[1], pool[2]), rgb, pool[6], pool[7])
		if island:
			view.scenery.twilight = preload("res://replay/twilight.gd").new(
				env, view.sun, [mat, palms], view.lights
			)
		return
	if not bay:
		# The hotels have warm architectural lighting below their rooflines.
		# Separate these pools from the white trusses above the street.
		for site in [
			Vector3(-1282, 44, -394),
			Vector3(-1247, 43, -279),
			Vector3(-1338, 78, -314),
			Vector3(-1226, 26, -165),
			Vector3(-1128, 24, -101),
			Vector3(-1086, 42, -1054),
			Vector3(-939, 41, -1313),
			Vector3(-904, 31, -1248),
			Vector3(-963, 28, -188),
			Vector3(-1009, 31, -326)
		]:
			lamp(view, site, Color("ffb86d"), 4.9, 92.)
		lamp(view, Vector3(-908, 38, -277), Color("ff592e"), 6., 112.)
		lamp(view, Vector3(-646, 33, -856), Color("388aff"), 6., 75.)
		lamp(view, Vector3(-597, 34, -859), Color("f72a86"), 5., 65.)
		lamp(view, Vector3(19, 17, -1240), Color("e123b0"), 4.2, 77.)
		lamp(view, Vector3(-72, 17, -1150), Color("3a6ee5"), 5.8, 91.)
		lamp(view, Vector3(79, 23, 43), Color("ffa971"), 2.2, 108.)
	# A pool of light covers several neighbouring truss fixtures.
	for i in range(0, view.path.size(), 18 if bay else 24):
		var point: Vector3 = view.path[i]
		if bay:
			# The tour path is at eye height. Both the Blender light pools
			# and the reflected trusses are measured from the road surface.
			point = view.race.road.line[i]
			lamp(view, point + Vector3.UP * 8.78, Color("fffdf6"), 6.85, 23.)
			if i < 340 or (i >= 2770 and i < 3010) or i >= 4280:
				var hue := Color("ffc370") if i < 3010 else Color("61dfff")
				var right: Vector3 = (
					(view.path[(i + 1) % view.path.size()] - point).normalized().cross(Vector3.UP)
				)
				lamp(view, point + right * 11. + Vector3.UP * 4., hue, 3.55, 16.)
			continue
		point = view.race.road.line[i]
		lamp(view, point + Vector3.UP * 8.73, Color("f5f4ff"), 7.36, 23.)
		if i >= 3510 and i < 5070 and i % 48 == 0:
			var side := 1 if i % 96 == 0 else -1
			var hue := Color("ff4393") if side == 1 else Color("54bfff")
			lamp(view, point + Vector3(12 * side, 4, 0), hue, 8., 23.)
		if i >= 1650 and i < 2300 and i % 48 == 0:
			lamp(view, point + Vector3.UP * 4, Color("7464ff"), 3.4, 27.)
	for i in range(0, view.race.road.line.size() - view.path.size(), 23):
		var p: Vector3 = view.race.road.line[view.path.size() + i]
		lamp(view, p + Vector3.UP * 6.5, Color("fff6dd"), 6., 19.)


# Rotate the wheel about its axle. Each passenger cabin remains level.
class ObservationWheel:
	var center: Vector3
	var axis: Vector3
	var rim := []
	var cabins := {}

	var period: float

	func _init(city: Node3D, hub: Vector3, axle: Vector3, seconds := 1800.):
		center = hub
		axis = axle
		period = seconds
		for item in city.get_children():
			if item.name.begins_with("WheelRim"):
				rim.append(item)
			elif item.name.begins_with("WheelPod"):
				cabins[item] = item.get_aabb().get_center() - center

	func present(seconds: float):
		var turn := Basis(axis, TAU * fposmod(seconds, period) / period)
		var motion := Transform3D(turn, center - turn * center)
		for beam in rim:
			beam.transform = motion
		for pod in cabins:
			var offset: Vector3 = cabins[pod]
			pod.position = turn * offset - offset
