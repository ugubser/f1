extends RefCounted
## All overrides and set dressing are owned by a single study. Toggling
## between A and B neither reloads the course nor changes the exposure.
const Lighting = preload("res://benchmark/lighting.gd")
const Cockpit = preload("res://benchmark/cockpit.gd")
const Takes = preload("res://benchmark/takes.gd")
const Roadside = preload("res://benchmark/roadside.gd")
const SURFACE = preload("res://benchmark/pavement.gdshader")
const GRASS = preload("res://benchmark/verge.gdshader")
const STONE = preload("res://art/fairmont/stone.tres")
var kit: Cockpit
var pavement := ShaderMaterial.new()
var batches: Array[MeshInstance3D] = []
var original: ShaderMaterial
var turf: Array[MeshInstance3D] = []
var summer: ShaderMaterial
var grass := ShaderMaterial.new()
var trackside: Roadside
var light: Lighting
var circuit: int


func _init(host, model, rain):
	circuit = host.race.circuit
	trackside = Roadside.new(host)
	host.city.add_child(trackside)
	light = Lighting.new(host, trackside)
	kit = Cockpit.new(model, circuit, rain != null)
	pavement.shader = SURFACE
	for key in ["asphalt", "asphalt_normal", "asphalt_rough"]:
		pavement.set_shader_parameter(key, STONE.get_shader_parameter(key))
	if rain:
		pavement.set_shader_parameter("track_water", rain.depth)
		pavement.set_shader_parameter("water_uv", rain.road.get_shader_parameter("water_uv"))
		pavement.set_shader_parameter("overcast", rain.sky.get_shader_parameter("rain_sky"))
	var night := circuit == Takes.SINGAPORE
	pavement.set_shader_parameter("night", night)
	pavement.set_shader_parameter("street", circuit == Takes.MONACO)
	# The export splits by finish. Only the asphalt batches have the 0.1
	# vertex tag. Plaster, cladding, kerbs and paint keep their own materials.
	var group := "Boulevard" if night else "Surfaces"
	for mesh in host.city.get_children():
		if circuit == Takes.MONZA and mesh.name.begins_with("Turf"):
			turf.append(mesh)
			if not summer:
				summer = mesh.get_active_material(0)
				grass.shader = GRASS
				for key in ["grass", "grass_normal"]:
					grass.set_shader_parameter(key, summer.get_shader_parameter(key))
		if not mesh.name.begins_with(group):
			continue
		var arrays: Array = mesh.mesh.surface_get_arrays(0)
		var color: Color = arrays[Mesh.ARRAY_COLOR][0]
		if absf(color.a - .1) < .015:
			batches.append(mesh)
			original = mesh.material_override


func enable(value: bool):
	kit.enable(value)
	trackside.visible = value
	light.enable(value)
	for mesh in batches:
		mesh.material_override = pavement if value else original
	for mesh in turf:
		mesh.material_override = grass if value else null


func present(time: float, s: float, speed: float):
	kit.present(s, speed)
	light.present(s)
	pavement.set_shader_parameter("water_time", time)


func remove():
	enable(false)
	trackside.free()
	kit.remove()
