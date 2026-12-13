extends RefCounted
## Districts, light banks and lenses for the 2024 Las Vegas study.
const SECTIONS := ["strip", "sphere", "paddock", "koval", "props"]
const RADII := [341., 238., 438., 295., 218., 1940.]
const DETAILS := [
	["Sphere · Koval", Vector3(108, 16, -1174), Vector3(-77, 35, -1262), 68.],
	["Bellagio · Fountain Club", Vector3(-1088, 48, -235), Vector3(-1300, 48, -314), 82.],
	["Boulevard · southbound", Vector3(-1063, 19, -538), Vector3(-1070, 20, -398), 65.],
	["Pit lane", Vector3(-86, 9.4, 84), Vector3(-40, 9, 30), 68.],
	["Koval floodlights", Vector3(-255, 9, -773), Vector3(-254, 6, -507), 42.],
]


static func lamp(view, point: Vector3, color: Color, energy: float, reach: float):
	var light := OmniLight3D.new()
	light.position = point
	light.light_color = color
	light.light_energy = energy
	light.omni_range = reach
	light.omni_attenuation = 0.78
	view.lights.add_child(light)


static func setup(view, animate: bool):
	var env: Environment = view.env
	var sky := ShaderMaterial.new()
	sky.shader = preload("res://art/vegas/dusk.gdshader")
	env.sky.sky_material = sky
	env.ambient_light_color = Color("abb6e3")
	env.ambient_light_energy = 0.17
	env.tonemap_exposure = 1.22
	env.tonemap_white = 4.0
	env.fog_light_color = Color("614c69")
	env.fog_density = 0.00017
	env.glow_enabled = true
	env.glow_intensity = 0.64
	env.glow_strength = 0.86
	env.glow_hdr_threshold = 1.08
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	view.sun.light_color = Color("bbcfff")
	view.sun.light_energy = 0.16
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://art/vegas/night.gdshader")
	var surfaces := preload("res://art/fairmont/stone.tres")
	for key in ["asphalt", "asphalt_normal", "asphalt_rough"]:
		mat.set_shader_parameter(key, surfaces.get_shader_parameter(key))
	for item in view.city.get_children():
		if not item.name.begins_with("Fence"):
			item.material_override = mat
	view.scenery.attraction = ObservationWheel.new(view.city)
	view.scenery.materials.append(mat)
	view.scenery.set_enabled(animate)
	for i in range(0, view.path.size(), 24):
		var point: Vector3 = view.path[i]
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
	const CENTER := Vector3(-626, 91, -856)
	var rim := []
	var cabins := {}

	func _init(city: Node3D):
		for item in city.get_children():
			if item.name.begins_with("WheelRim"):
				rim.append(item)
			elif item.name.begins_with("WheelPod"):
				cabins[item] = item.get_aabb().get_center() - CENTER

	func present(seconds: float):
		var axis := Vector3(-sin(.29), 0., -cos(.29))
		var turn := Basis(axis, TAU * fposmod(seconds, 1800.) / 1800.)
		var motion := Transform3D(turn, CENTER - turn * CENTER)
		for beam in rim:
			beam.transform = motion
		for pod in cabins:
			var offset: Vector3 = cabins[pod]
			pod.position = turn * offset - offset
