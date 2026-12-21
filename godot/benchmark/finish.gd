extends RefCounted
## All overrides and set dressing are owned by a single study. Toggling
## between A and B neither reloads the course nor changes the exposure.
const Lighting = preload("res://visuals/lighting.gd")
const Cockpit = preload("res://visuals/cockpit.gd")
const Takes = preload("res://benchmark/takes.gd")
const Surface = preload("res://visuals/surface.gd")
const Roadside = preload("res://visuals/roadside.gd")
var kit: Cockpit
var pavement: ShaderMaterial
var batches: Array[MeshInstance3D] = []
var original: ShaderMaterial
var turf: Array[MeshInstance3D] = []
var grass: ShaderMaterial
var trackside: Roadside
var light: Lighting
var circuit: int
var wet := false


func _init(host, model, rain):
	circuit = host.race.circuit
	wet = rain != null
	trackside = Roadside.new(host)
	host.city.add_child(trackside)
	light = Lighting.new(host, trackside)
	if circuit == Takes.MONACO:
		# The two light levels share a sky material. Give each its own
		# filtered reflections so a tunnel cut cannot relight the other.
		light.treatment.sky = light.original.sky.duplicate()
	kit = Cockpit.new(model, circuit, rain != null)
	# Duplicate the actual day or night material, including the Interactive
	# water texture. The shader dispatches by finish, even in mixed batches.
	var group := "Boulevard" if circuit == Takes.SINGAPORE else "Surfaces"
	for mesh in host.city.get_children():
		if circuit == Takes.MONZA and mesh.name.begins_with("Turf"):
			turf.append(mesh)
			if not grass:
				grass = Surface.verge(mesh.get_active_material(0), true)
		if mesh.name.begins_with(group):
			batches.append(mesh)
			if not original:
				original = mesh.material_override
	pavement = original.duplicate()
	Surface.apply(pavement, circuit, host.path)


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
	if wet:
		kit.water(float(kit.car.material_override.get_shader_parameter("body_water")))
		pavement.set_shader_parameter("water_time", time)
	light.present(s)


func remove():
	enable(false)
	trackside.free()
	kit.remove()
