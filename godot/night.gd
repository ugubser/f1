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


static func setup(view, animate: bool, wheel: Array):
	var bay: bool = view.race.circuit == view.Venues.SINGAPORE
	var env: Environment = view.env
	var sky := ShaderMaterial.new()
	sky.shader = preload("res://art/vegas/dusk.gdshader")
	sky.set_shader_parameter("bay", bay)
	env.sky.sky_material = sky
	env.ambient_light_color = Color("abb6e3")
	env.ambient_light_energy = 0.17
	env.tonemap_exposure = 1.22
	env.tonemap_white = 4.0
	env.fog_light_color = Color("1f2c42") if bay else Color("614c69")
	env.fog_density = 0.000166 if bay else 0.00017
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
	var surfaces := preload("res://art/fairmont/stone.tres")
	for key in ["asphalt", "asphalt_normal", "asphalt_rough"]:
		mat.set_shader_parameter(key, surfaces.get_shader_parameter(key))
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
	# New venues export the hub and unit axle alongside the path.
	var center := Vector3(-626, 91, -856)
	var axis := Vector3(-sin(.29), 0., -cos(.29))
	if not wheel.is_empty():
		center = view.vec(wheel[0])
		axis = view.vec(wheel[1]).normalized()
	view.scenery.attraction = ObservationWheel.new(view.city, center, axis)
	view.scenery.materials.append(mat)
	view.scenery.setup(view.city, animate, false, true)
	# A pool of light covers several neighbouring truss fixtures.
	for i in range(0, view.path.size(), 18 if bay else 24):
		var point: Vector3 = view.path[i]
		if bay:
			lamp(view, point + Vector3.UP * 8.78, Color("fffdf6"), 7.55, 23.)
			if i < 340 or (i >= 2770 and i < 3010) or i >= 4280:
				var hue := Color("ffc370") if i < 3010 else Color("61dfff")
				var right: Vector3 = (
					(view.path[(i + 1) % view.path.size()] - point).normalized().cross(Vector3.UP)
				)
				lamp(view, point + right * 11. + Vector3.UP * 4., hue, 3.55, 16.)
			continue
		lamp(view, point + Vector3.UP * 7.55, Color("e5edff"), 8.7, 23.)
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
