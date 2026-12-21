extends Node
## The city and car meshes belong to a single World3D. Only the viewpoints and render targets vary.
const Pod = preload("res://visuals/tv_pod.gd")
const NAMES := ["Single", "Split", "Trio", "Grid", "Focus"]
const COUNTS := [1, 2, 3, 4, 4]
const MODES := ["chase", "onboard", "birdseye"]
const TITLES := {
	"orbit": "Orbit",
	"trackside": "Trackside",
	"director": "Director",
	"chase": "Chase",
	"onboard": "Onboard",
	"pod": "TV pod",
	"birdseye": "Overhead"
}
var venue := 9523
var layout := 0
var active := 0
var enlarged := false
var dock := true
var cameras: Array[Camera3D] = []
var ports: Array[SubViewport] = []
var tiles: Array[Rect2] = []
var drivers := [0, 81, 55, 4]
var modes := ["chase", "onboard", "birdseye", "chase"]
var fixed := [false, false, false, false]
var orbit_distance := [10., 10., 10., 10.]
var angles := [0., 0., 0., 0.]
var heights := [5., 5., 5., 5.]
var lenses := [0., 0., 0., 0.]
var instruments := [true, true, true, true]
var mounts := [{}, {}, {}, {}]
var aims := [{}, {}, {}, {}]
var broadcast := [false, false, false, false]
var hairpin := [false, false, false, false]
var radii := [9., 5., 39., 9.]
var presets := [0, 0, 0, 0]
var delay_ms := 0
var config := ConfigFile.new()
var file := "user://viewer.cfg"
var dirty := true
var pending := false
var last_assignment := ""
var arrangement := []


func setup(tour: Camera3D, preferences: String, preset_count: int, id: int):
	file = preferences
	if file:
		config.load(file)
	delay_ms = clampi(config.get_value("viewer", "delay_ms", 0), 0, 300000)
	layout = clampi(config.get_value("viewer", "layout", 0), 0, NAMES.size() - 1)
	active = clampi(config.get_value("viewer", "active", 0), 0, count() - 1)
	dock = config.get_value("viewer", "dock", true)
	for i in 4:
		var port := SubViewport.new()
		port.render_target_update_mode = SubViewport.UPDATE_DISABLED
		port.world_3d = get_viewport().world_3d
		port.screen_space_aa = get_viewport().screen_space_aa
		port.size = Vector2i(2, 2)
		add_child(port)
		ports.append(port)
		var cam := Camera3D.new()
		cam.keep_aspect = Camera3D.KEEP_WIDTH
		cam.far = tour.far
		port.add_child(cam)
		cameras.append(cam)
		var key := str(i)
		drivers[i] = clampi(config.get_value(key, "driver", drivers[i]), 0, 999)
		instruments[i] = config.get_value(key, "instruments", true)
		lenses[i] = config.get_value(key, "lens", 0.)
		var mode = config.get_value(key, "mode", modes[i])
		if mode in MODES or mode in ["orbit", "pod"]:
			modes[i] = mode
	switch_venue(id, tour, preset_count)


func view_key(i: int) -> String:
	return str(i) if venue == 9523 else "%d/%d" % [venue, i]


func clear_mounts():
	for i in 4:
		mounts[i] = {}
		aims[i] = {}
		if modes[i] == "trackside":
			modes[i] = "chase"


func switch_venue(id: int, tour: Camera3D, preset_count: int):
	venue = id
	clear_mounts()
	for i in 4:
		var cam := cameras[i]
		cam.attributes = null
		var key := view_key(i)
		presets[i] = clampi(config.get_value(key, "preset", 0), 0, preset_count - 1)
		var pose = config.get_value(key, "pose", tour.transform)
		fixed[i] = config.get_value(key, "fixed", false)
		cam.transform = pose if pose is Transform3D and pose.is_finite() else tour.transform
		cam.fov = clampf(config.get_value(key, "fov", tour.fov), 1, 175)
		cam.near = config.get_value(key, "near", tour.near)
		radii[i] = clampf(config.get_value(key, "radius", 40.7), 0.4, 2600)


func remember():
	if not file:
		return
	config.set_value("viewer", "delay_ms", delay_ms)
	config.set_value("viewer", "layout", layout)
	config.set_value("viewer", "active", active)
	config.set_value("viewer", "dock", dock)
	for i in 4:
		var key := str(i)
		config.set_value(key, "driver", drivers[i])
		config.set_value(key, "mode", modes[i])
		config.set_value(key, "lens", lenses[i])
		config.set_value(key, "instruments", instruments[i])
		key = view_key(i)
		config.set_value(key, "preset", presets[i])
		config.set_value(key, "fixed", fixed[i])
		if fixed[i]:
			config.set_value(key, "pose", cameras[i].transform)
			config.set_value(key, "fov", cameras[i].fov)
			config.set_value(key, "near", cameras[i].near)
			config.set_value(key, "radius", radii[i])
	if config.save(file) != OK:
		push_warning("Could not save viewer preferences.")


func count() -> int:
	return COUNTS[layout]


func settings() -> Array:
	var items := []
	for i in count():
		var mode: String = "director" if broadcast[i] else modes[i]
		var item := {
			"id": "cam-%d" % (i + 1),
			# TV pod is the second local mount of the API's onboard camera.
			"mode": "onboard" if mode == "pod" else mode,
			"driver": drivers[i] if drivers[i] else null,
			"hud": instruments[i],
			"fov": fov(i)
		}
		if mode == "trackside":
			item.position = mounts[i]
			if aims[i]:
				item.target = aims[i]
		items.append(item)
	return items


func fov(i: int) -> float:
	if lenses[i]:
		return lenses[i]
	if modes[i] == "pod":
		return Pod.mount(venue).w
	return 68. if modes[i] == "onboard" else 55.


func sync(api):
	pending = true
	if api.busy:
		return
	if api.loaded:
		pending = false
		# A driver PATCH also clears team radio. A lens adjustment must leave it playing.
		var patch: Dictionary = {"cameras": settings()}
		var assignment := "%s/%d/%d" % [api.view_path, active, drivers[active]]
		if assignment != last_assignment:
			last_assignment = assignment
			patch.selectedDriver = drivers[active] if drivers[active] else null
		await api.command(patch, true)


static func rectangles(kind: int, area: Rect2) -> Array[Rect2]:
	var result: Array[Rect2] = []
	var w := area.size.x
	var h := area.size.y
	match kind:
		0:
			result.append(area)
		1, 3:
			var rows := 1 if kind == 1 else 2
			for i in rows * 2:
				result.append(
					Rect2(
						area.position + Vector2((i % 2) * w / 2, (i / 2) * h / rows),
						Vector2(w / 2, h / rows)
					)
				)
		2, 4:
			var rows: int = COUNTS[kind] - 1
			var side := w * (0.37 if kind == 2 else 0.31)
			result.append(Rect2(area.position, Vector2(w - side, h)))
			for i in rows:
				result.append(
					Rect2(area.position + Vector2(w - side, h * i / rows), Vector2(side, h / rows))
				)
	return result


func arrange(area: Rect2, scale: float):
	var focus := active if enlarged else -1
	var next := [area, scale, layout, focus]
	if arrangement == next:
		return
	arrangement = next
	tiles = rectangles(layout, area)
	for i in 4:
		var port := ports[i]
		if i >= tiles.size() or (enlarged and active != i):
			port.render_target_update_mode = SubViewport.UPDATE_DISABLED
			if i < tiles.size():
				tiles[i] = Rect2()
			if port.size.x > 2:
				port.size = Vector2i(2, 2)
			continue
		tiles[i] = (area if enlarged else tiles[i]).grow(-2)
		var pixels := Vector2i((tiles[i].size * scale).round())
		if pixels != port.size:
			port.size = pixels
			dirty = true


func render():
	if dirty:
		for i in tiles.size():
			if tiles[i].has_area():
				ports[i].render_target_update_mode = SubViewport.UPDATE_ONCE
		dirty = false


func suspend():
	arrangement.clear()
	tiles.clear()
	pending = false
	enlarged = false
	for port in ports:
		port.render_target_update_mode = SubViewport.UPDATE_DISABLED
		port.size = Vector2i(2, 2)
