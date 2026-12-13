extends Node3D
## Offline tour, server-timed multiview replay and live timing.
const Venues = preload("res://venues.gd")
const Night = preload("res://night.gd")
var world := WorldEnvironment.new()
var city: Node3D
var lights: Node3D
var details: Array
var venue: Dictionary
const Hud = preload("res://hud.gd")
const SPEEDS := [0.5, 1.0, 2.0]
const TOUR_RATE := 24.0
const PROFILES := ["Auto", "Eco", "Balanced", "High"]
var camera := Camera3D.new()
var env := Environment.new()
var forward_plus := RenderingServer.get_current_rendering_method() == "forward_plus"
var sun := DirectionalLight3D.new()
var hud := Hud.new()
var race := preload("res://replay/field.gd").new()
var screens = race.screens
var tour_camera := camera
var preferences := "user://viewer.cfg"
var scenery := preload("res://scenery.gd").new()
var benchmark := preload("res://profile.gd").new()
var presets: Array[Dictionary] = []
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
	camera.far = 5500
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	add_child(camera)
	add_child(world)
	add_child(sun)
	add_child(race)
	race.setup()
	get_tree().auto_accept_quit = false
	load_city(race.MONACO)
	profile = clampi(screens.config.get_value("viewer", "quality", 0), 0, PROFILES.size() - 1)
	get_window().title = (
		"F1 Replay  ·  " + ProjectSettings.get_setting("application/config/version")
	)
	add_child(hud)
	hud.setup(self)
	get_viewport().size_changed.connect(apply_quality)
	apply_quality()
	Engine.max_fps = 60


func load_city(id: int):
	var initial := city == null
	if not initial:
		city.free()
		lights.free()
		path.clear()
		presets.clear()
		foliage.clear()
		scenery = preload("res://scenery.gd").new()
		camera = tour_camera
		distance = 0
	venue = Venues.RACES[id]
	details = venue.details.duplicate()
	var survey := Venues.directory(id) + str(venue.slug) + ".json"
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(survey))
	var radii: Array = venue.radii
	if id in [Venues.SINGAPORE, Venues.BAKU, Venues.MIAMI]:
		var mid := floori(data.pit.size() * .5)
		details.append(
			[
				"Pit lane",
				vec(data.pit[mid - 34]) + Vector3.UP * 3.5,
				vec(data.pit[mid + 12]) + Vector3.UP * 1.4,
				64.
			]
		)
	for i in data.cameras.size():
		var source: Array = data.cameras[i]
		var p: Array = source[1]
		var pose := Transform3D(Basis(vec(p[0]), vec(p[1]), vec(p[2])).orthonormalized(), vec(p[3]))
		presets.append(
			{"title": source[0].substr(4), "pose": pose, "fov": source[2], "radius": radii[i]}
		)
	for detail in details:
		var eye: Vector3 = detail[1]
		var pose := Transform3D(Basis.IDENTITY, eye).looking_at(detail[2])
		presets.append(
			{
				"title": detail[0],
				"pose": pose,
				"fov": detail[3],
				"radius": eye.distance_to(detail[2])
			}
		)
	landmarks = data.landmarks
	for p in data.path:
		path.append(vec(p))
	city = Node3D.new()
	city.name = "MonteCarlo" if id == Venues.MONACO else venue.title.to_pascal_case()
	add_child(city)
	lights = Node3D.new()
	add_child(lights)
	var directory := "res://art/%s/" % venue.slug
	for section in venue.sections:
		var district: Node3D = load(directory + section + ".scn").instantiate()
		for child in district.get_children():
			child.owner = null
			child.reparent(city, false)
		district.free()
	var fence := ShaderMaterial.new()
	fence.shader = preload("res://art/monaco/fence.gdshader")
	var stone := preload("res://art/fairmont/stone.tres").duplicate()
	stone.set_shader_parameter("tunnel", id == Venues.MONACO)
	for mesh in city.get_children():
		if mesh.name.begins_with("Fence"):
			mesh.material_override = fence
			mesh.visibility_range_end = 80
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif mesh.name.begins_with("Surfaces"):
			mesh.material_override = stone
		elif mesh.name.begins_with("Guest_"):
			mesh.visibility_range_end = 110
		elif mesh.name.begins_with("Leaf_") and not mesh.name.begins_with("Leaf_canopy"):
			mesh.visibility_range_end = 95
		elif mesh is MultiMeshInstance3D:
			foliage.append(mesh)
	env = Environment.new()
	daylight()
	race.configure(path, data, id)
	select_view(0)
	if initial:
		screens.setup(tour_camera, preferences, presets.size())
	else:
		screens.switch_venue(id, tour_camera, presets.size())
		hud.rebuild_course()
	var animate: bool = screens.config.get_value("viewer", "scenery", true)
	for cam in screens.cameras + [tour_camera]:
		cam.attributes = null
	if venue.night:
		Night.setup(self, animate)
	else:
		if id == Venues.MONACO:
			scenery.gallery(self)
		elif id == Venues.BAKU:
			sun.look_at(Vector3(385, -346, 193))
			sun.light_color = Color("ffe3bf")
			env.fog_light_color = Color("dcd6cf")
			env.fog_density = .000115
		elif id == Venues.MIAMI:
			sun.look_at(Vector3(-185, -530, -172))
			sun.light_energy = 1.68
			env.ambient_light_color = Color("cceaff")
		scenery.setup(city, animate)
	apply_quality()


func daylight():
	var sky := ShaderMaterial.new()
	sky.shader = preload("res://art/fairmont/daylight.gdshader")
	sky.set_shader_parameter("courtyard", preload("res://art/fairmont/piazza_bologni_2k.hdr"))
	env.sky = Sky.new()
	env.sky.sky_material = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("deeaff")
	env.ambient_light_energy = 0.38
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.ssao_radius = 1.4
	env.ssao_intensity = 2.35
	env.ssao_light_affect = 0.43
	env.ssil_intensity = 0.38
	env.ssr_max_steps = 48
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.02
	env.tonemap_white = 2.2
	env.fog_enabled = true
	env.fog_light_color = Color("bfd9f1")
	env.fog_density = 0.00009
	env.fog_sky_affect = 0.0
	world.environment = env
	sun.look_at(Vector3(-375, -555, 230))
	sun.light_color = Color("fff3e6")
	sun.light_energy = 1.45
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS


func apply_quality():
	screens.dirty = true
	var pixels := get_window().size
	var max_height: float = [1080, 800, 1080, 1600][profile]
	var cap := minf(1.0, max_height / sqrt(float(pixels.x) * pixels.y * 9 / 16))
	get_viewport().scaling_3d_scale = maxf(0.25, cap * (auto_scale if profile == 0 else 1.0))
	if forward_plus:
		env.ssao_enabled = profile >= 2 or (profile == 0 and auto_scale >= 0.9)
		env.ssil_enabled = profile == 3
		env.ssr_enabled = profile == 3
		if profile == 3:
			get_viewport().scaling_3d_scale = 1.0
	var samples := Viewport.MSAA_2X
	if profile == 1 or (profile == 0 and auto_scale < 0.9):
		samples = Viewport.MSAA_DISABLED
	elif profile == 3:
		samples = Viewport.MSAA_4X
	get_viewport().msaa_3d = samples
	for port in screens.ports:
		port.msaa_3d = samples
		port.scaling_3d_scale = get_viewport().scaling_3d_scale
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
	if fps < 52:
		auto_scale = maxf(0.66, auto_scale - 0.1)
	elif fps > 56:
		auto_scale = minf(1.0, auto_scale + 0.05)
	if previous != auto_scale:
		apply_quality()


func _notification(what):
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		store_camera()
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
	camera.transform = presets[preset].pose
	camera.fov = presets[preset].fov
	camera.near = 1.0 if preset == 5 else 0.09
	radius = presets[preset].radius
	apply_quality()
	store_camera()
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


func store_camera():
	if race.native:
		screens.radii[screens.active] = radius
		screens.presets[screens.active] = preset


func use_camera():
	camera = screens.cameras[screens.active] if race.native else tour_camera
	if race.native:
		preset = screens.presets[screens.active]
		radius = screens.radii[screens.active]
	apply_quality()
	hud.queue_redraw()


func activate(i: int):
	if not race.native or i == screens.active or i >= screens.count():
		return
	store_camera()
	screens.active = i
	use_camera()
	if race.api.loaded:
		race.update_selection()


func open_session(id: int):
	hud.visible = true
	store_camera()
	hud.scrubbing = false
	hud.clean = false
	hud.help_open = false
	hud.menu.close()
	if race.api.active:
		race.stop()
	playing = false
	free = false
	touring = false
	if id in Venues.RACES and race.circuit != id:
		load_city(id)
	get_viewport().disable_3d = id >= 0
	if id >= 0:
		race.start(id)
	use_camera()
	if id < 0:
		select_view(preset)


func fairmont_portrait(measure: bool):
	var api = race.api
	var run: int = api.generation
	select_view(0)
	# A fixed trackside lens, framed on the leader's recorded pass at 0:42.
	camera.position = Vector3(197.847, 19.608, -100.756)
	var aim := Vector3(190.206, 18.928, -98.203)
	camera.look_at(aim)
	camera.fov = 47.0
	radius = camera.position.distance_to(aim)
	store_camera()
	var start := int(race.motion.state.playback.start)
	await api.command({"action": "seek", "time": start + 42000})
	if measure and run == api.generation and api.loaded:
		await api.command({"action": "play"})
		if run == api.generation and api.loaded and race.motion.state.playback.playing:
			benchmark.start(self)


func act(action: String):
	if action in ["sessions", "settings"]:
		hud.menu.open(action)
		return
	if action == "venue":
		if not race.api.active:
			var ids := Venues.RACES.keys()
			load_city(ids[(ids.find(race.circuit) + 1) % ids.size()])
		return
	if action == "race":
		open_session(-1 if race.api.active else race.circuit)
		return
	if action == "details" and race.api.active and not race.native:
		return
	if action == "broadcast":
		if race.native and race.api.loaded:
			var enable: bool = not screens.broadcast[screens.active]
			race.following = true
			screens.broadcast[screens.active] = enable
			free = false
			hud.queue_redraw()
		return
	if action in ["fairmont", "portrait", "profile_fairmont", "hairpin"]:
		if race.circuit != Venues.MONACO or not race.native or not race.api.loaded or race.api.busy:
			return
		if action == "hairpin":
			# Match lens 06 of the approved Blender study. Preserve pane assignments.
			select_view(0)
			camera.position = Vector3(208.5, 36.5, -90.3)
			camera.look_at(Vector3(190.2, 18.94, -98.21))
			camera.fov = 23.66
			screens.hairpin[screens.active] = true
			race.api.command(
				{"action": "seek", "time": int(race.motion.state.playback.start) + 40000}
			)
		elif action == "fairmont":
			select_view(0)
			var start := int(race.motion.state.playback.start)
			race.api.command({"action": "seek", "time": start + 44500})
		else:
			fairmont_portrait(action == "profile_fairmont")
		return
	if action == "fullscreen":
		get_window().mode = (
			Window.MODE_WINDOWED
			if get_window().mode in [Window.MODE_FULLSCREEN, Window.MODE_EXCLUSIVE_FULLSCREEN]
			else Window.MODE_FULLSCREEN
		)
		return
	if action.begins_with("driver/"):
		race.choose(int(action.get_slice("/", 1)))
		return
	if action == "layout":
		action = "layout/%d" % ((screens.layout + 1) % screens.NAMES.size())
	if action.begins_with("layout/") and race.native:
		store_camera()
		race.change_layout(int(action.get_slice("/", 1)))
		use_camera()
		return
	if action == "tab":
		activate((screens.active + 1) % screens.count())
	if action in ["dock", "expand"] and race.native:
		if action == "dock":
			screens.dock = not screens.dock
			screens.remember()
		else:
			screens.enlarged = not screens.enlarged
		screens.dirty = true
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
		"details":
			var first := presets.size() - details.size()
			select_view(first if preset < first else first + (preset - first + 1) % details.size())
		"scenery":
			scenery.set_enabled(not scenery.enabled)
			screens.config.set_value("viewer", "scenery", scenery.enabled)
			store_camera()
			screens.remember()
			screens.dirty = true
		"quality":
			set_quality((profile + 1) % PROFILES.size())
		"help":
			hud.help_open = not hud.help_open
		"reset":
			if not race.api.active or race.native:
				select_view(preset)
		"hide":
			if race.native:
				hud.clean = not hud.clean
			elif not race.api.active:
				hud.visible = not hud.visible
	hud.queue_redraw()


func set_quality(value: int):
	profile = value
	screens.config.set_value("viewer", "quality", profile)
	store_camera()
	screens.remember()
	apply_quality()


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
		if key >= KEY_1 and key <= KEY_9 and (not race.api.active or race.native):
			select_view(key - KEY_1)
		var commands := {
			KEY_LEFT: "prev",
			KEY_RIGHT: "next",
			KEY_SPACE: "play",
			KEY_R: "reset",
			KEY_H: "hide",
			KEY_SLASH: "help",
			KEY_G: "quality",
			KEY_N: "scenery",
			KEY_T: "speed",
			KEY_B: "race",
			KEY_Z: "venue",
			KEY_C: "camera",
			KEY_L: "lines",
			KEY_J: "back",
			KEY_K: "ahead",
			KEY_F: "fairmont",
			KEY_Y: "hairpin",
			KEY_U: "broadcast",
			KEY_I: "details",
			KEY_0: "portrait",
			KEY_O: "sessions",
			KEY_V: "layout",
			KEY_TAB: "tab",
			KEY_X: "expand",
			KEY_M: "dock",
			KEY_F11: "fullscreen",
			KEY_P: "settings"
		}
		if commands.has(key):
			act(commands[key])
		if key == KEY_ESCAPE:
			if screens.enlarged and not hud.clean and not hud.help_open:
				act("expand")
			hud.clean = false
			hud.help_open = false
			hud.visible = true
			hud.queue_redraw()
	elif race.api.active and not race.native:
		return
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
	benchmark.tick(self)
	if (
		not race.api.active
		or (race.native and race.api.loaded and race.motion.state.playback.playing)
	):
		sample_performance(delta)
	var movement := Vector3(
		int(Input.is_physical_key_pressed(KEY_D)) - int(Input.is_physical_key_pressed(KEY_A)),
		int(Input.is_physical_key_pressed(KEY_E)) - int(Input.is_physical_key_pressed(KEY_Q)),
		int(Input.is_physical_key_pressed(KEY_S)) - int(Input.is_physical_key_pressed(KEY_W))
	)
	if movement and not hud.menu.page and (not race.api.active or race.native):
		translate_view(
			(
				camera.basis
				* movement.normalized()
				* delta
				* (70 if Input.is_key_pressed(KEY_SHIFT) else 12)
			)
		)
	elif playing and not hud.menu.page:
		seek(distance + delta * TOUR_RATE * SPEEDS[speed])
	if race.api.active:
		var high := camera.position.y >= 160
		var last_shown := race.shown
		var last_sequence := race.previous_sequence
		var previous_time := race.time
		if race.native:
			store_camera()
			screens.arrange(hud.camera_area(), get_viewport().get_final_transform().get_scale().x)
		race.update()
		if race.native and (screens.hairpin[screens.active] or screens.broadcast[screens.active]):
			radius = screens.radii[screens.active]
		elif race.following:
			free = false
			radius = 9.0 if race.mode() == "chase" else (39.0 if race.mode() == "birdseye" else 5.0)
		if high != (camera.position.y >= 160):
			apply_quality()
		if (
			last_shown != race.shown
			or last_sequence != race.previous_sequence
			or previous_time != race.time
		):
			hud.queue_redraw()
	scenery.update(self, delta)
