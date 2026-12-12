extends Node3D
const Road = preload("res://replay/road.gd")
const PAINT = preload("res://art/cars/paint.gdshader")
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
const MODES := ["chase", "onboard", "birdseye"]
const TITLES := {"chase": "Chase", "onboard": "Onboard", "birdseye": "Overhead"}
var api := preload("res://replay/client.gd").new()
var motion = api.motion
var road: Road
var models := {}
var markers := {}
var target := 0
var order := []
var following := false
var shown := 0
var time := -1.0
var first_load := false
var instruments := []
var stale := false
var previous_time := -1.0
var previous_sequence := -1
var previous_window := -1


func setup(path: PackedVector3Array, pit: Array):
	road = Road.new(path, pit)
	api.process_priority = -10
	add_child(api)


func build_models():
	for pair in TEAMS:
		var mesh = load("res://art/cars/" + pair + ".res")
		for number in pair.split("-"):
			var car := MeshInstance3D.new()
			car.mesh = mesh
			car.visible = false
			var paint := ShaderMaterial.new()
			paint.shader = PAINT
			paint.set_shader_parameter("decals", load("res://art/cars/" + number + ".png"))
			car.material_override = paint
			models[int(number)] = car
			add_child(car)


func start():
	if models.is_empty():
		build_models()
	following = true
	first_load = true
	api.start()


func clear_field():
	for car in models.values():
		car.visible = false
	markers.clear()
	instruments = []
	order = []
	target = 0
	shown = 0
	time = -1
	previous_time = -1
	previous_sequence = -1
	previous_window = -1


func stop():
	following = false
	clear_field()
	await api.stop()


func mode() -> String:
	return motion.state.settings.cameras[0].mode if api.loaded else "chase"


func act(action: String):
	if not api.loaded or api.busy:
		return
	var p: Dictionary = motion.state.playback
	match action:
		"prev", "next":
			if order.is_empty():
				return
			var i := order.find(target) + (1 if action == "next" else -1)
			following = true
			api.command({"selectedDriver": order[posmod(i, order.size())]}, true)
		"camera":
			var index := posmod(MODES.find(mode()) + 1, MODES.size()) if following else 0
			following = true
			api.command(
				{"cameras": [{"id": "cam-1", "mode": MODES[index], "fov": [55, 68, 55][index]}]},
				true
			)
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
	if not api.loaded:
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
	var selected = motion.state.settings.selectedDriver
	target = int(selected) if selected != null else 0
	if selected == null:
		for n in order:
			if motion.cars[n].position == 1:
				target = n
				break


func update(camera: Camera3D):
	if not api.loaded:
		if previous_sequence >= 0:
			clear_field()
		return
	if first_load:
		first_load = false
		api.command({"action": "speed", "speed": 1})
	time = motion.time_ms(Time.get_ticks_msec())
	if (
		time != previous_time
		or previous_sequence != motion.state.sequence
		or previous_window != motion.window_version
	):
		previous_time = time
		previous_sequence = motion.state.sequence
		previous_window = motion.window_version
		refresh_order()
		markers.clear()
		stale = false
		shown = 0
		for n in models:
			var car: MeshInstance3D = models[n]
			var sample: Dictionary = motion.sample(n, time)
			car.visible = false
			if sample.is_empty() or not motion.cars.has(n):
				continue
			var transform3 := road.pose(sample.xy, sample.lateral)
			if transform3 == Transform3D.IDENTITY:
				continue
			if n == target:
				stale = sample.stale
			car.transform = transform3
			car.visible = true
			shown += 1
			markers[n] = road.world(sample.xy)
			var tire = motion.cars[n].tire
			var rubber: String = RUBBER.get(tire.compound if tire != null else "", "111319")
			car.material_override.set_shader_parameter("compound", Color(rubber))
			car.material_override.set_shader_parameter("stale", sample.stale)
		instruments = motion.instruments(target, time)
	if following and markers.has(target):
		track(camera, models[target])


func track(camera: Camera3D, car: MeshInstance3D):
	var config: Dictionary = motion.state.settings.cameras[0]
	var forward := car.basis.x
	var up := car.basis.y
	var pos := car.position
	camera.near = 0.07
	camera.fov = rad_to_deg(
		(
			2
			* atan(
				(
					tan(deg_to_rad(config.fov) * 0.5)
					* camera.get_viewport().get_visible_rect().size.aspect()
				)
			)
		)
	)
	match config.mode:
		"onboard":
			camera.position = pos + forward * 0.88 + up * 1.12
			camera.look_at(camera.position + forward * 20 - up * 1.65)
		"birdseye":
			camera.position = pos + Vector3.UP * 39
			camera.look_at(pos, Vector3.FORWARD)
		"chase":
			camera.position = pos - forward * 8.8 + up * 3.0
			camera.look_at(pos + forward * 5.5 + up * 0.55)
