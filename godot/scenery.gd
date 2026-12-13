extends RefCounted
## Decorative animation never drives the API clock or the position of a car.
const MOTION = preload("res://art/scenery.gdshader")
const WATER = preload("res://art/water.gdshader")
const TYPES := ["Foliage", "Flags", "Yachts", "Fans", "Sea"]
const DETAILS := [
	["Fairmont flags", Vector3(179, 27.7, -96), Vector3(188, 28.3, -85), 66.0],
	["Moorings", Vector3(-336, 10, 367), Vector3(-298, 6, 326), 60.0],
	["Tabac", Vector3(-431, 6, 380), Vector3(-447, 5.9, 396), 59.0],
	["Casino clock", Vector3(30, 55, -64), Vector3(56, 53.4, -26), 65.],
	["Louis II", Vector3(208, 9, 70), Vector3(192, 8, 96), 70.],
	["Swimming pool", Vector3(-435, 15, 574), Vector3(-413, 2, 535), 63.],
	["La Rascasse", Vector3(-347, 13, 782), Vector3(-330, 4.9, 759), 72.],
	["Pit lane", Vector3(-407, 7.6, 642), Vector3(-421, 4, 594), 58.]
]
var attraction: RefCounted
var enabled := true
var seconds := -1.0
var ambient := 0.0
var materials: Array[ShaderMaterial] = []
var batches := {}
var leaves: Array[ShaderMaterial] = []
var guests: Array[ShaderMaterial] = []
var tunnel := PackedVector3Array()


func setup(city: Node3D, animate: bool):
	for kind in TYPES.size():
		var mat := ShaderMaterial.new()
		mat.shader = WATER if TYPES[kind] == "Sea" else MOTION
		if mat.shader == MOTION:
			mat.set_shader_parameter("kind", kind)
		materials.append(mat)
	for item in city.get_children():
		if item.name.begins_with("Guest_"):
			var guest: ShaderMaterial = item.multimesh.mesh.surface_get_material(0)
			if not guests.has(guest):
				guests.append(guest)
			item.extra_cull_margin = 0.12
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
	for leaf in leaves + guests:
		leaf.set_shader_parameter("moving", value)
	for item in batches:
		item.material_override = batches[item] if enabled else null
	seconds = -1.0


func present(t: float):
	if not enabled or t < 0.0 or t == seconds:
		return
	seconds = t
	if attraction:
		attraction.present(t)
	for leaf in leaves + guests:
		leaf.set_shader_parameter("scene_seconds", seconds)
	for mat in materials:
		mat.set_shader_parameter("scene_seconds", seconds)


# Spatial metering is deterministic on seek, pause and camera cuts. Each pane
# owns its attributes, so a camera on the quay stays at daylight exposure.
func gallery(view):
	tunnel = view.path.slice(1445, 1827)
	for i in range(4, tunnel.size(), 10):
		var light := OmniLight3D.new()
		light.position = tunnel[i] + Vector3.UP * 2.55
		light.light_color = Color("ffdfb6")
		light.light_energy = 1.17 if i < 165 else 1.48
		light.omni_range = 8.6
		light.omni_attenuation = 0.84
		view.lights.add_child(light)
	for cam in view.screens.cameras + [view.tour_camera]:
		cam.attributes = CameraAttributesPractical.new()


func expose(cam: Camera3D):
	if tunnel.is_empty():
		return
	var weight := 0.0
	var best := INF
	var along := 0.0
	var pos := cam.position
	for i in range(0, tunnel.size() - 1, 3):
		var end := mini(i + 3, tunnel.size() - 1)
		var a := tunnel[i]
		if (
			absf(pos.x - a.x) > 11
			or absf(pos.z - a.z) > 11
			or pos.y < a.y - 1.5
			or pos.y > a.y + 4.48
		):
			continue
		var v := tunnel[end] - a
		var f := clampf((pos - a).dot(v) / v.length_squared(), 0, 1)
		var d := (pos - a - v * f) * Vector3(1, 0, 1)
		if d.length_squared() < best:
			best = d.length_squared()
			along = i + (end - i) * f
	if best < 42.25:
		weight = (
			smoothstep(0., 38., along)
			* (0.27 + 0.73 * smoothstep(148., 197., along))
			* (1.0 - smoothstep(351., 381., along))
		)
	cam.attributes.exposure_multiplier = 1.0 + 0.42 * weight


func update(view, delta: float):
	if view.race.native:
		for i in view.screens.count():
			expose(view.screens.cameras[i])
	else:
		expose(view.tour_camera)
	if view.race.api.active:
		if view.race.native and view.race.api.loaded and view.race.time >= 0:
			present((view.race.time - view.race.motion.state.playback.start) / 1000.)
	elif view.touring:
		present(view.distance / view.TOUR_RATE)
	else:
		if not view.hud.menu.visible:
			ambient += delta
		present(ambient)
