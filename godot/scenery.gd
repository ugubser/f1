extends RefCounted
## Decorative animation never drives the API clock or the position of a car.
const MOTION = preload("res://art/scenery.gdshader")
const WATER = preload("res://art/water.gdshader")
const TYPES := ["Foliage", "Flags", "Yachts", "Fans", "Sea"]
var attraction: RefCounted
var wet_surface: RefCounted
var twilight: RefCounted
var enabled := true
var seconds := -1.0
var ambient := 0.0
var materials: Array[ShaderMaterial] = []
var batches := {}
var leaves: Array[ShaderMaterial] = []
var guests: Array[ShaderMaterial] = []
var tunnel := PackedVector3Array()


## The static bake and the animated material use the same body of water.
static func water(venue: Dictionary) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = WATER
	mat.set_shader_parameter("lake", venue.has("park_sun"))
	if venue.slug == "baku":
		mat.set_shader_parameter("caspian", true)
	return mat


func setup(city: Node3D, animate: bool, venue: Dictionary):
	var offset := materials.size()
	for kind in TYPES.size():
		if TYPES[kind] == "Sea":
			materials.append(water(venue))
		else:
			var mat := ShaderMaterial.new()
			mat.shader = MOTION
			mat.set_shader_parameter("kind", kind)
			materials.append(mat)
	for item in city.get_children():
		if item.name.begins_with("Guest_"):
			var guest: ShaderMaterial = item.multimesh.mesh.surface_get_material(0)
			if not guests.has(guest):
				guests.append(guest)
			item.extra_cull_margin = 0.12
			continue
		if item.name.begins_with("Leaf_") or item.name.begins_with("Gum_"):
			var leaf: ShaderMaterial = item.multimesh.mesh.surface_get_material(0)
			if not leaves.has(leaf):
				leaves.append(leaf)
			item.extra_cull_margin = 0.15
			continue
		var kind := 0 if item is MultiMeshInstance3D or item.name.begins_with("Crown") else -1
		# Repeated rows of people retain their own animation, even as a MultiMesh.
		if item.name.begins_with("Fans_"):
			kind = TYPES.find("Fans")
		elif (
			venue.night and not (item.name.begins_with("Flags") or item.name.begins_with("Yachts"))
		):
			# The night shader reflects the skyline and animates palms.
			continue
		elif item.name.begins_with("Static_"):
			continue
		if kind < 0:
			# bake.gd appends a numeric batch index. A prefix match would
			# give Monaco's distant Seats the same shader as the Sea.
			kind = TYPES.find(String(item.name).rstrip("0123456789"))
		if kind >= 0:
			batches[item] = materials[offset + kind]
			item.extra_cull_margin = 0.8
	set_enabled(animate)


func set_enabled(value: bool):
	enabled = value
	if wet_surface:
		wet_surface.set_enabled(value)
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
		# Daylight reaches the first open bays. The covered stretch
		# picks up a much warmer pool of light under the closed ceiling.
		light.light_color = Color("e4efff").lerp(Color("ffcd8b"), smoothstep(126., 185., i))
		light.light_energy = lerpf(.92, 1.64, smoothstep(126., 185., i))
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
	if twilight:
		var timing: bool = view.race.api.active and view.race.native and view.race.api.loaded
		twilight.present(view.race.time if timing else -1.)
	if view.race.native:
		for i in view.screens.count():
			expose(view.screens.cameras[i])
	else:
		expose(view.tour_camera)
	if view.race.api.active:
		if view.race.native and view.race.api.loaded and view.race.time >= 0:
			present(
				(
					fposmod(view.race.time / 1000., 86400.)
					if view.race.api.live
					else (view.race.time - view.race.motion.state.playback.start) / 1000.
				)
			)
	elif view.touring:
		present(view.distance / view.TOUR_RATE)
	else:
		if not view.hud.menu.visible:
			ambient += delta
		present(ambient)
