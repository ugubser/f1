extends Node3D
## Independent offline tour and server-timed Monaco replay.
const Hud = preload("res://hud.gd")
const RADII := [40.7, 54.2, 173.0, 20.0, 23.0, 1449.0]
const SPEEDS := [0.5, 1.0, 2.0]
const TOUR_RATE := 24.0
const PROFILES := ["Auto", "Eco", "Balanced", "High"]
var camera := Camera3D.new()
var sun := DirectionalLight3D.new()
var hud := Hud.new()
var race := preload("res://replay/field.gd").new()
var presets: Array
var landmarks: Array
var path := PackedVector3Array()
var preset := 0
var radius := 40.7
var touring := false
var playing := false
var free := false
var distance := 0.0
var speed := 1
var profile := 0
var auto_scale := 1.0
var sample_time := 0.0
var sample_frames := 0
var foliage: Array[MultiMeshInstance3D] = []


func vec(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


func _ready():
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/monaco.json"))
	presets = data.cameras
	landmarks = data.landmarks
	for p in data.path:
		path.append(vec(p))
	var city: Node3D = load("res://art/monaco.scn").instantiate()
	add_child(city)
	for mesh in city.get_children():
		if mesh is MultiMeshInstance3D:
			foliage.append(mesh)
	daylight()
	camera.far = 5500
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	add_child(camera)
	add_child(race)
	race.setup(path, data.pit)
	get_tree().auto_accept_quit = false
	select_view(0)
	add_child(hud)
	hud.setup(self)
	get_viewport().size_changed.connect(apply_quality)
	apply_quality()
	Engine.max_fps = 60


func daylight():
	var env := Environment.new()
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color("3374c5")
	sky.sky_horizon_color = Color("cde4f4")
	sky.sky_curve = 0.28
	sky.ground_horizon_color = sky.sky_horizon_color
	env.sky = Sky.new()
	env.sky.sky_material = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("deeaff")
	env.ambient_light_energy = 0.72
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.1
	env.tonemap_white = 2.2
	env.fog_enabled = true
	env.fog_light_color = Color("bfd9f1")
	env.fog_density = 0.00009
	env.fog_sky_affect = 0.0
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	add_child(sun)
	sun.look_at(Vector3(-375, -555, 230))
	sun.light_color = Color("fff3da")
	sun.light_energy = 1.22
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS


func apply_quality():
	var pixels := get_window().size
	var max_height: float = [1080, 800, 1080, 1600][profile]
	var cap := minf(1.0, max_height / sqrt(float(pixels.x) * pixels.y * 9 / 16))
	get_viewport().scaling_3d_scale = maxf(0.25, cap * (auto_scale if profile == 0 else 1.0))
	var samples := Viewport.MSAA_2X
	if profile == 1 or (profile == 0 and auto_scale < 0.9):
		samples = Viewport.MSAA_DISABLED
	elif profile == 3:
		samples = Viewport.MSAA_4X
	get_viewport().msaa_3d = samples
	sun.directional_shadow_max_distance = [140, 70, 140, 260][profile]
	for instance in foliage:
		instance.visibility_range_end = (
			[380, 190, 380, 0][profile] if camera.position.y < 160 else 0
		)


func sample_performance(delta: float):
	if profile != 0:
		return
	sample_time += delta
	sample_frames += 1
	if sample_time < 2.5:
		return
	var fps := sample_frames / sample_time
	sample_frames = 0
	sample_time = 0
	var previous := auto_scale
	if fps < 43:
		auto_scale = maxf(0.66, auto_scale - 0.1)
	elif fps > 56:
		auto_scale = minf(1.0, auto_scale + 0.05)
	if previous != auto_scale:
		apply_quality()


func _notification(what):
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		if race.api.active:
			get_tree().create_timer(1.5).timeout.connect(get_tree().quit)
			await race.stop()
		get_tree().quit()


func select_view(index: int):
	race.following = false
	preset = posmod(index, presets.size())
	playing = false
	free = false
	touring = false
	var p: Array = presets[preset][1]
	camera.transform = Transform3D(
		Basis(vec(p[0]), vec(p[1]), vec(p[2])).orthonormalized(), vec(p[3])
	)
	camera.fov = presets[preset][2]
	camera.near = 1.0 if preset == 5 else 0.09
	radius = RADII[preset]
	apply_quality()
	hud.queue_redraw()


func point_at(offset: float) -> Vector3:
	var i := floori(offset)
	return path[posmod(i, path.size())].lerp(path[posmod(i + 1, path.size())], offset - i)


func tour_location() -> String:
	var title := "Start / finish"
	for marker in landmarks:
		if marker[0] > distance:
			break
		title = marker[1]
	return title


func seek(offset: float):
	var entering := not touring
	free = false
	touring = true
	distance = fposmod(offset, path.size())
	camera.fov = 90
	camera.near = 0.09
	radius = 7
	camera.position = point_at(distance)
	camera.look_at(point_at(distance + 6))
	if entering:
		apply_quality()
	hud.queue_redraw()


func act(action: String):
	if action == "fairmont" and race.api.loaded and not race.api.busy:
		select_view(0)
		var start := int(race.motion.state.playback.start)
		race.api.command({"action": "seek", "time": start + 44500})
		return
	if action == "race":
		hud.scrubbing = false
		select_view(preset)
		if race.api.active:
			race.stop()
		else:
			race.start()
		hud.queue_redraw()
		return
	if (
		race.api.active
		and action in ["prev", "next", "camera", "play", "speed", "lines", "back", "ahead"]
	):
		race.act(action)
		return
	match action:
		"prev":
			select_view(preset - 1)
		"next":
			select_view(preset + 1)
		"play":
			seek(distance)
			playing = not playing
		"speed":
			speed = (speed + 1) % SPEEDS.size()
		"quality":
			profile = (profile + 1) % PROFILES.size()
			apply_quality()
		"help":
			hud.help_open = not hud.help_open
		"reset":
			select_view(preset)
		"hide":
			hud.visible = not hud.visible
	hud.queue_redraw()


func manual():
	race.following = false
	free = true
	touring = false
	playing = false
	camera.near = 0.09
	hud.queue_redraw()


func translate_view(shift: Vector3):
	manual()
	var high := camera.position.y >= 160
	camera.position += shift
	if high != (camera.position.y >= 160):
		apply_quality()


func orbit(motion: Vector2):
	var before := camera.basis.z * radius
	camera.rotation.y -= motion.x * 0.004
	camera.rotation.x = clampf(camera.rotation.x - motion.y * 0.004, -1.55, 1.55)
	translate_view(camera.basis.z * radius - before)


func zoom(factor: float):
	var new_radius := clampf(radius * factor, 0.4, 2600)
	translate_view(camera.basis.z * (new_radius - radius))
	radius = new_radius


func _unhandled_input(event):
	if event is InputEventKey and event.pressed and not event.echo:
		var key: int = event.keycode
		if key >= KEY_1 and key <= KEY_6:
			select_view(key - KEY_1)
		var commands := {
			KEY_LEFT: "prev",
			KEY_RIGHT: "next",
			KEY_SPACE: "play",
			KEY_R: "reset",
			KEY_H: "hide",
			KEY_SLASH: "help",
			KEY_G: "quality",
			KEY_T: "speed",
			KEY_B: "race",
			KEY_C: "camera",
			KEY_L: "lines",
			KEY_J: "back",
			KEY_K: "ahead",
			KEY_F: "fairmont"
		}
		if commands.has(key):
			act(commands[key])
		if key == KEY_ESCAPE:
			hud.help_open = false
			hud.visible = true
			hud.queue_redraw()
	elif event is InputEventMouseMotion:
		if (
			event.button_mask & MOUSE_BUTTON_MASK_RIGHT
			or (event.shift_pressed and event.button_mask & MOUSE_BUTTON_MASK_LEFT)
		):
			translate_view(
				camera.basis * Vector3(-event.relative.x, event.relative.y, 0) * radius * 0.0015
			)
		elif event.button_mask & MOUSE_BUTTON_MASK_LEFT:
			orbit(event.relative)
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			zoom(0.87)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			zoom(1.15)
	elif event is InputEventMagnifyGesture:
		zoom(1 / maxf(event.factor, 0.01))
	elif event is InputEventPanGesture:
		zoom(exp(event.delta.y * 0.03))


func _process(delta):
	sample_performance(delta)
	var movement := Vector3(
		int(Input.is_physical_key_pressed(KEY_D)) - int(Input.is_physical_key_pressed(KEY_A)),
		int(Input.is_physical_key_pressed(KEY_E)) - int(Input.is_physical_key_pressed(KEY_Q)),
		int(Input.is_physical_key_pressed(KEY_S)) - int(Input.is_physical_key_pressed(KEY_W))
	)
	if movement:
		translate_view(
			(
				camera.basis
				* movement.normalized()
				* delta
				* (70 if Input.is_key_pressed(KEY_SHIFT) else 12)
			)
		)
	elif playing:
		seek(distance + delta * TOUR_RATE * SPEEDS[speed])
	if race.api.active:
		var high := camera.position.y >= 160
		var last_sequence := race.previous_sequence
		var previous_time := race.time
		race.update(camera)
		if race.following:
			free = false
			radius = 9.0 if race.mode() == "chase" else (39.0 if race.mode() == "birdseye" else 5.0)
		if high != (camera.position.y >= 160):
			apply_quality()
		if last_sequence != race.previous_sequence or previous_time != race.time:
			hud.queue_redraw()
