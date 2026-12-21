extends Node3D
const Road = preload("res://replay/road.gd")
const Vehicle = preload("res://replay/vehicle.gd")
const Pod = preload("res://visuals/tv_pod.gd")
const Venues = preload("res://venues.gd")
const MONACO := Venues.MONACO
const TEAMS := [
	"16-55", "4-81", "44-63", "1-11", "14-18", "2-23", "10-31", "3-22", "24-77", "20-27"
]
const RUBBER := {
	"HARD": "ffffff",
	"MEDIUM": "ffdc20",
	"SOFT": "f82739",
	"INTERMEDIATE": "2ada68",
	"WET": "2582ff"
}
var circuit := MONACO
var catalog := Vehicle.catalog
var faces: Array = []
var night := false
var prepared := ""
var wet_surface: RefCounted
var directory := "res://art/"
var screens := preload("res://replay/screens.gd").new()
var native := false
var stale := {}
var leader := 0
var api := preload("res://replay/client.gd").new()
var motion = api.motion
var road: Road
var vehicle: Vehicle
var city: Node3D
var starting_grid := preload("res://replay/starting_grid.gd").new()
var models := {}
var projections := {}
var shots := PackedVector3Array()
var markers := {}
var target := 0
var order := []
var following: bool:
	get:
		return native and not screens.fixed[screens.active]
	set(value):
		if native:
			screens.hairpin[screens.active] = false
			screens.broadcast[screens.active] = false
			screens.fixed[screens.active] = not value
			screens.dirty = true
var shown := 0
var time := -1.0
var first_load := false
var previous_time := -1.0
var previous_sequence := -1
var previous_window := -1


func setup():
	api.process_priority = -10
	add_child(api)
	add_child(screens)


func configure(path: PackedVector3Array, survey: Dictionary, id: int, scene: Node3D):
	starting_grid.clear()
	city = scene
	circuit = id
	directory = Venues.directory(id) if id in Venues.RACES else ""
	faces = []
	prepared = ""
	release_models()
	shots.clear()
	road = Road.new(path, survey.pit, survey)
	if id in Venues.RACES:
		road.crossing = Venues.RACES[id].get("crossing", Vector2i(-1, -1))
	if not directory:
		for i in road.line.size():
			var begin := 0 if i < road.main_size else road.main_size
			var end := road.main_size if i < road.main_size else road.line.size()
			var anchor := mini(end - 1, begin + floori((i - begin) / 30.) * 30 + 22)
			shots.append(
				road.line[anchor] + Vector3.UP * 4.8 + road.tangent(anchor).cross(Vector3.UP) * 4.
			)
		return
	var shots_path := directory + str(survey.get("shots_file", "shots.json"))
	for shot in JSON.parse_string(FileAccess.get_file_as_string(shots_path)):
		var eye := Vector3(shot[1], shot[2], shot[3])
		for i in int(shot[0]):
			shots.append(eye)
	assert(shots.size() == road.line.size())


func build_models(entries: Dictionary = {}, year := 2024, closeups := true):
	if wet_surface:
		wet_surface.emitters.clear()
	release_models()
	vehicle = Vehicle.new(road, directory, faces, circuit if closeups else 0)
	var lineup := {}
	if entries.is_empty():
		# Offline studies can have substitutions or a vacant seat (zero).
		for pair in TEAMS:
			for seat in pair.split("-"):
				var number: int = Venues.RACES[circuit].seats.get(int(seat), int(seat))
				if number > 0:
					lineup[number] = [pair, str(number)]
	else:
		for n in entries:
			var spec: Dictionary = catalog.get("%d/%s" % [year, entries[n].teamName], {})
			var key: String = spec.get("chassis", "4-81")
			var image := (
				""
				if not float(n) in spec.get("numbers", [])
				else (str(n) if year == 2024 else key + "-" + str(n))
			)
			lineup[n] = [key, image]
	for number in lineup:
		var pair: String = lineup[number][0]
		var art: String = lineup[number][1]
		var tint := Color.WHITE if art else Color(entries[number].color)
		var car := vehicle.make_car(number, pair, art, tint, night, circuit == Venues.SINGAPORE)
		car.visible = false
		if wet_surface:
			wet_surface.attach(car, number)
		projections[car] = vehicle.projections[car]
		models[number] = car
		add_child(car)


func release_models():
	for car in models.values():
		car.free()
	models.clear()
	projections.clear()
	vehicle = null


func start(id := 9523):
	native = false
	prepared = ""
	first_load = id != 0
	api.start(id, screens.delay_ms)


func activate_scene(year: int):
	build_models(motion.cars, year)
	paint_grid()
	for i in 4:
		if not models.has(screens.drivers[i]):
			screens.drivers[i] = 0
	native = true
	screens.pending = true
	screens.dirty = true
	previous_sequence = -1


func paint_grid():
	var boxes: Array = motion.state.geometry.get("gridBoxes", [])
	if circuit in Venues.RACES and not api.live and boxes.size() >= starting_grid.MIN_BOXES:
		var file := "res://art/%s/grid.json" % Venues.RACES[circuit].slug
		var mask: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file))
		starting_grid.apply(city, mask, road, vehicle, boxes, night)


func clear_field():
	starting_grid.clear()
	if wet_surface:
		wet_surface.update({}, 0.)
	for car in models.values():
		car.visible = false
	markers.clear()
	stale.clear()
	leader = 0
	order = []
	target = 0
	shown = 0
	time = -1
	previous_time = -1
	previous_sequence = -1
	previous_window = -1


func stop():
	if native:
		screens.remember()
	native = false
	screens.hairpin.fill(false)
	screens.broadcast.fill(false)
	screens.suspend()
	clear_field()
	await api.stop()


func mode() -> String:
	return screens.modes[screens.active]


func driver(i: int) -> int:
	return screens.drivers[i] if screens.drivers[i] else leader


func change_layout(index: int):
	if not native or not api.loaded:
		return
	screens.layout = index
	screens.enlarged = false
	screens.active = mini(screens.active, screens.count() - 1)
	# A null driver resolves to selectedDriver on the API. Pin each pane independently.
	if screens.count() > 1:
		for i in screens.count():
			if not screens.drivers[i] and leader:
				screens.drivers[i] = leader
	update_selection()


func update_selection():
	target = driver(screens.active)
	screens.dirty = true
	screens.remember()
	screens.sync(api)


func choose(n: int):
	if not api.loaded or not motion.cars.has(n):
		return
	if native:
		screens.drivers[screens.active] = n
		screens.last_assignment = ""
		if not screens.broadcast[screens.active]:
			following = true
		update_selection()
	else:
		api.command({"selectedDriver": n}, true)


func act(action: String):
	if not api.loaded:
		return
	var p: Dictionary = motion.state.playback
	if action in ["prev", "next"]:
		if not order.is_empty():
			var i := order.find(target) + (1 if action == "next" else -1)
			choose(order[posmod(i, order.size())])
		return
	if action in ["camera", "pod"] and native:
		if action == "pod":
			screens.modes[screens.active] = "onboard" if following and mode() == "pod" else "pod"
		else:
			var index := (screens.MODES.find(mode()) + 1) % screens.MODES.size() if following else 0
			screens.modes[screens.active] = screens.MODES[index]
		following = true
		update_selection()
		return
	if api.live or api.busy:
		return
	match action:
		"play":
			api.command({"action": "pause" if p.playing else "play"})
		"speed":
			var rates: Array = p.supportedSpeeds
			api.command(
				{"action": "speed", "speed": int(rates[(rates.find(p.speed) + 1) % rates.size()])}
			)
		"lines":
			if motion.state.settings.overlays.has("estimatedLines"):
				api.command(
					{
						"overlays":
						{"estimatedLines": not motion.state.settings.overlays.estimatedLines}
					},
					true
				)
		"back", "ahead":
			api.command(
				{
					"action": "seek",
					"time":
					roundi(clampf(time + (-5000 if action == "back" else 5000), p.start, p.end))
				}
			)


func seek(fraction: float):
	if not api.loaded or api.live:
		return
	var p: Dictionary = motion.state.playback
	api.command({"action": "seek", "time": roundi(lerpf(p.start, p.end, fraction))})


func refresh_order():
	# Display the API's classification. Do not infer a running order from distances.
	order = motion.cars.keys()
	order.sort_custom(
		func(a, b):
			var pa = motion.cars[a].position
			var pb = motion.cars[b].position
			if pa == pb:
				return a < b
			return pb == null or (pa != null and pa < pb)
	)
	leader = 0
	for n in order:
		if motion.cars[n].position == 1:
			leader = n
			break
	var selected = motion.state.settings.selectedDriver
	target = driver(screens.active) if native else (int(selected) if selected != null else leader)


func update():
	if not api.loaded:
		if previous_sequence >= 0:
			screens.pending = native
			clear_field()
		return
	if first_load:
		first_load = false
		api.command({"action": "speed", "speed": 1})
	if native and screens.pending and not api.busy:
		screens.sync(api)
	time = motion.time_ms(Time.get_ticks_msec())
	if (
		api.live
		or time != previous_time
		or previous_sequence != motion.state.sequence
		or previous_window != motion.window_version
	):
		if previous_sequence != motion.state.sequence:
			refresh_order()
		previous_time = time
		previous_sequence = motion.state.sequence
		previous_window = motion.window_version
		sample_field(time)
	if native and screens.dirty:
		for i in screens.count():
			var car = models.get(driver(i))
			if screens.hairpin[i]:
				var elapsed: float = time - motion.state.playback.start
				if (
					elapsed >= 40000
					and elapsed <= 44000
					and models[16].visible
					and not stale.get(16, true)
				):
					var aim: Vector3 = models[16].transform * Vector3(0, 0.43, 0)
					screens.cameras[i].look_at(aim)
					screens.radii[i] = screens.cameras[i].position.distance_to(aim)
			elif screens.broadcast[i] and car and car.visible:
				direct(i, car)
			elif not screens.fixed[i] and car and car.visible:
				track(screens.cameras[i], car, screens.modes[i], i)
		screens.render()


# Both playback and offline review consume the same timestamped API samples.
func sample_field(at_ms: float):
	markers.clear()
	stale.clear()
	var samples := {}
	shown = 0
	for n in motion.cars:
		var sample: Dictionary = motion.sample(n, at_ms)
		if not sample.is_empty():
			markers[n] = sample.xy
			stale[n] = sample.stale
			samples[n] = sample
	if native:
		if wet_surface:
			wet_surface.update(motion.state, at_ms)
		update_models(samples)
		screens.dirty = true
	else:
		shown = markers.size()


func update_models(samples: Dictionary):
	for n in models:
		var car: MeshInstance3D = models[n]
		if not markers.has(n):
			car.visible = false
			continue
		var sample: Dictionary = samples[n]
		if not place_car(n, sample):
			continue
		shown += 1


func place_car(n: int, sample: Dictionary) -> bool:
	var car: MeshInstance3D = models[n]
	var transform3 := road.sample_pose(sample, projections[car])
	car.visible = transform3 != Transform3D.IDENTITY
	if not car.visible:
		return false
	car.transform = transform3
	var tire = motion.cars[n].tire
	var rubber: String = RUBBER.get(tire.compound if tire != null else "", "111319")
	car.material_override.set_shader_parameter("compound", Color(rubber))
	car.material_override.set_shader_parameter("stale", sample.stale)
	var speed := 0.
	if not sample.stale and not projections[car].held and sample.get("segment_ms", 0.) > 0.:
		speed = 100. * sample.course.length() / (sample.segment_ms * road.fit.length())
	vehicle.present(car, road, Color(rubber), sample.stale, speed)
	if wet_surface:
		# Reuse the displayed lap's authored water level. A seek or switch
		# of season must clear the lacquer and cockpit together with the road.
		Vehicle.water(car, wet_surface.amount)
		wet_surface.present(n, speed, vehicle.curvature(road, projections[car].station))
	return true


# Fixed trackside mounts and a pan/zoom on the displayed car. No lookahead.
func direct(i: int, car: MeshInstance3D):
	var camera := screens.cameras[i]
	var station: int = projections[car].station
	var aim := car.transform * Vector3(0, 0.58, 0)
	camera.position = shots[station]
	var delta := aim - camera.position
	screens.radii[i] = delta.length()
	camera.near = 0.1
	camera.fov = clampf(rad_to_deg(2.0 * atan(6.6 / (delta.length() + 1.5))), 12.0, 90.0)
	# An overhead gantry can be directly above the driver.
	var up := Vector3.UP if absf(delta.normalized().y) < 0.99999 else road.tangent(station)
	camera.look_at(aim, up)


func track(camera: Camera3D, car: MeshInstance3D, perspective: String, i: int):
	var pos := car.position
	var aspect := camera.get_viewport().get_visible_rect().size.aspect()
	if perspective == "pod":
		var mount := Pod.mount(circuit)
		if screens.lenses[i]:
			mount.w = screens.lenses[i]
		Pod.frame(camera, car.transform, mount, aspect)
		return
	camera.near = 0.07
	camera.fov = rad_to_deg(2. * atan(tan(deg_to_rad(screens.fov(i)) * .5) * aspect))
	match perspective:
		"orbit":
			camera.position = (
				pos
				+ Vector3(
					cos(screens.angles[i]) * screens.orbit_distance[i],
					screens.heights[i],
					sin(screens.angles[i]) * screens.orbit_distance[i]
				)
			)
			camera.look_at(pos + Vector3.UP * .6)
		"trackside":
			var mount: Dictionary = screens.mounts[i]
			camera.position = road.world(Vector2(mount.x, mount.y)) + Vector3.UP * mount.z * .1
			var target_point := pos + Vector3.UP * .65
			var aim: Dictionary = screens.aims[i]
			if aim:
				target_point = road.world(Vector2(aim.x, aim.y)) + Vector3.UP * aim.z * .1
			if camera.position.distance_squared_to(target_point) > .001:
				camera.look_at(
					target_point,
					(
						Vector3.FORWARD
						if (
							(
								Vector2(
									camera.position.x - target_point.x,
									camera.position.z - target_point.z
								)
								. length()
							)
							< .01
						)
						else Vector3.UP
					)
				)

		"chase", "onboard":
			Vehicle.follow(camera, car.transform, perspective == "onboard")
		"birdseye":
			camera.position = pos + Vector3.UP * 39
			camera.look_at(pos, Vector3.FORWARD)
