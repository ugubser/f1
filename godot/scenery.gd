extends RefCounted
## Decorative animation never drives the API clock or the position of a car.
const MOTION = preload("res://art/scenery.gdshader")
const WATER = preload("res://art/water.gdshader")
const TYPES := ["Foliage", "Flags", "Yachts", "Fans", "Sea"]
const DETAILS := [
	["Fairmont flags", Vector3(179, 27.7, -96), Vector3(188, 28.3, -85), 66.0],
	["Moorings", Vector3(-336, 10, 367), Vector3(-298, 6, 326), 60.0],
	["Tabac", Vector3(-431, 6, 380), Vector3(-447, 5.9, 396), 59.0]
]
var enabled := true
var seconds := -1.0
var ambient := 0.0
var materials: Array[ShaderMaterial] = []
var batches := {}
var leaves: Array[ShaderMaterial] = []


func setup(city: Node3D, animate: bool):
	for kind in TYPES.size():
		var mat := ShaderMaterial.new()
		mat.shader = WATER if TYPES[kind] == "Sea" else MOTION
		if mat.shader == MOTION:
			mat.set_shader_parameter("kind", kind)
		materials.append(mat)
	for item in city.get_children():
		if item.name.begins_with("Guest_"):
			continue
		if item.name.begins_with("Leaf_"):
			var leaf: ShaderMaterial = item.multimesh.mesh.surface_get_material(0)
			if not leaves.has(leaf):
				leaves.append(leaf)
			item.extra_cull_margin = 0.15
			continue
		var kind := 0 if item is MultiMeshInstance3D or item.name.begins_with("Crown") else -1
		if kind < 0:
			for k in range(1, TYPES.size()):
				if item.name.begins_with(TYPES[k]):
					kind = k
					break
		if kind >= 0:
			batches[item] = materials[kind]
			item.extra_cull_margin = 0.8
	set_enabled(animate)


func set_enabled(value: bool):
	enabled = value
	for leaf in leaves:
		leaf.set_shader_parameter("moving", value)
	for item in batches:
		item.material_override = batches[item] if enabled else null
	seconds = -1.0


func present(t: float):
	if not enabled or t < 0.0 or t == seconds:
		return
	seconds = t
	for leaf in leaves:
		leaf.set_shader_parameter("scene_seconds", seconds)
	for mat in materials:
		mat.set_shader_parameter("scene_seconds", seconds)


func update(view, delta: float):
	if view.race.api.active:
		if view.race.native and view.race.api.loaded and view.race.time >= 0:
			present((view.race.time - view.race.motion.state.playback.start) / 1000.)
	elif view.touring:
		present(view.distance / view.TOUR_RATE)
	else:
		if not view.hud.menu.visible:
			ambient += delta
		present(ambient)
