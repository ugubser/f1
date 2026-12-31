extends Node3D
## Offline tour and practice, server-timed multiview replay and live timing.
const Venues = preload("res://venues.gd")
const Drive = preload("res://drive/session.gd")
const Night = preload("res://night.gd")
const Surface = preload("res://visuals/surface.gd")
const Scenery = preload("res://scenery.gd")
const Lighting = preload("res://visuals/lighting.gd")
const Hud = preload("res://hud.gd")
const SPEEDS := [0.5, 1.0, 2.0]
const TOUR_RATE := 24.0
const PROFILES := ["Auto", "Eco", "Balanced", "High"]
var drive: Drive
var campaigns: Drive.Saves
var review := false
var world := WorldEnvironment.new()
var city: Node3D
var lights: Node3D
var details: Array
var venue: Dictionary
var architecture := ""
var calendar := preload("res://calendar.gd").new()
var map_only := false
var placement := ""
var camera := Camera3D.new()
var env := Environment.new()
var forward_plus := RenderingServer.get_current_rendering_method() == "forward_plus"
var sun := DirectionalLight3D.new()
var hud := Hud.new()
var race := preload("res://replay/field.gd").new()
var screens = race.screens
var tour_camera := camera
var preferences := "user://viewer.cfg"
var scenery := Scenery.new()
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
	var args := OS.get_cmdline_user_args()
	review = "--visual-study" in args
	if review:
		preferences = ""
	var tour: int = Venues.MONZA if review else calendar.tour_id(args)
	var first_year: int
	if not review and "--drive" in args:
		tour = Drive.launch(args)
		first_year = int(Drive.Catalog.entries[tour].year)
	else:
		first_year = calendar.tour_year(args, tour)
	load_city(tour, {}, first_year)
	profile = clampi(screens.config.get_value("viewer", "quality", 0), 0, PROFILES.size() - 1)
	get_window().title = (
		"F1 Replay  ·  " + ProjectSettings.get_setting("application/config/version")
	)
	add_child(hud)
	hud.setup(self)
	get_viewport().size_changed.connect(apply_quality)
	apply_quality()
	Engine.max_fps = 60
	if review:
		set_process(false)
		set_process_unhandled_input(false)
		hud.hide()
		hud.process_mode = Node.PROCESS_MODE_DISABLED
		var study = load("res://benchmark/study.gd").new()
		add_child(study)
		study.setup(self)
	elif "--drive" in args:
		open_drive(tour)


func load_city(id: int, fallback: Dictionary = {}, year := 2024):
	var initial := city == null
	if not initial:
		city.free()
		lights.free()
		path.clear()
		presets.clear()
		foliage.clear()
		scenery = Scenery.new()
		camera = tour_camera
		distance = 0
	var study := id in Venues.RACES and fallback.is_empty()
	venue = (
		Venues.RACES[id]
		if study
		else (calendar.info(id) if fallback.is_empty() else fallback.venue)
	)
	if study and id == Venues.SHANGHAI_2026:
		venue = venue.merged({"title": "SHANGHAI 2026"}, true)
	details = venue.details.duplicate()
	var data: Dictionary
	if study:
		data = Venues.survey(id)
	else:
		data = calendar.survey(id) if fallback.is_empty() else fallback
	var radii: Array = venue.radii
	if study and id != Venues.MONACO and data.pit.size() >= 70:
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
	architecture = Venues.era(id, year)
	var sections: Array = venue.sections.duplicate()
	if architecture:
		sections.append(architecture)
	if id == Venues.HUNGARORING and architecture == "modern":
		presets[0].title = "Hungaroring grandstand"
	for section in sections:
		var district: Node3D = load(directory + section + ".scn").instantiate()
		for child in district.get_children():
			child.owner = null
			child.reparent(city, false)
		district.free()
	var fence := ShaderMaterial.new()
	fence.shader = preload("res://art/monaco/fence.gdshader")
	var stone := preload("res://art/fairmont/stone.tres").duplicate()
	stone.set_shader_parameter("tunnel", id == Venues.MONACO)
	if venue.has("asphalt"):
		stone.set_shader_parameter("asphalt_gain", venue.asphalt)
	if study and not review and not venue.night:
		Surface.apply(stone, id, path)
	var grass: ShaderMaterial
	for mesh in city.get_children():
		if mesh.name.begins_with("Fence"):
			mesh.material_override = fence
			mesh.visibility_range_end = 80
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif mesh.name.begins_with("Surfaces"):
			mesh.material_override = stone
		elif mesh.name.begins_with("Turf") and study and not review:
			if not grass:
				grass = Surface.verge(mesh.get_active_material(0), id == Venues.MONZA)
			mesh.material_override = grass
		elif mesh.name.begins_with("Guest_"):
			mesh.visibility_range_end = 110
		elif mesh.name.begins_with("Leaf_") and not mesh.name.begins_with("Leaf_canopy"):
			mesh.visibility_range_end = 95
		elif mesh is MultiMeshInstance3D:
			foliage.append(mesh)
	env = Environment.new()
	daylight()
	race.night = venue.night
	race.configure(path, data, id, city)
	if study and venue.has("wetness"):
		scenery.wet_surface = preload("res://replay/wet_surface.gd").new(stone, id, venue.wetness)
	race.wet_surface = scenery.wet_surface
	if not study:
		calendar.landscape(self, data)
		race.faces = calendar.pavement(self, race.road)
		calendar.viewpoints(self)
	select_view(0)
	if initial:
		screens.setup(tour_camera, preferences, presets.size(), id)
	else:
		screens.switch_venue(id, tour_camera, presets.size())
		hud.rebuild_course()
	var animate: bool = screens.config.get_value("viewer", "scenery", true)
	for cam in screens.cameras + [tour_camera]:
		cam.attributes = null
	if not study:
		if venue.night:
			calendar.illuminate(self)
		scenery.set_enabled(animate)
	elif venue.night:
		Night.setup(self, animate, data)
	else:
		if id == Venues.MONACO:
			# This courtyard probe is static. Finish filtering all reflection
			# levels together so a cut to the tunnel cannot show a partial sky.
			env.sky.process_mode = Sky.PROCESS_MODE_QUALITY
			scenery.gallery(self)
		if venue.has("park_sun"):
			var sky := ShaderMaterial.new()
			sun.look_at(venue.park_sun)
			var cloudy: bool = venue.get("cloud_cover", false)
			if cloudy:
				sky.shader = preload("res://art/trackside/overcast.gdshader")
				sky.set_shader_parameter("sky_map", load("res://art/trackside/overcast_soil_2k.hdr"))
			else:
				sky.shader = preload("res://art/trackside/park.gdshader")
				sky.set_shader_parameter("sky_map", load("res://art/trackside/je_gray_park_2k.hdr"))
				sky.set_shader_parameter("sun_direction", sun.global_basis.z)
			env.sky.sky_material = sky
			sun.light_color = Color("fff0d9")
			sun.light_energy = 1.92
			env.ambient_light_color = Color("d2e4ff")
			env.ambient_light_energy = .49
			env.fog_density = .000055
			if cloudy:
				sun.light_energy = 1.07
				sun.light_color = Color("fffcf9")
				env.ambient_light_color = Color("e2e5ef")
				env.ambient_light_energy = .58
				env.fog_light_color = Color("c2c8d4")
				env.fog_density = .000097
			elif id == Venues.MIAMI:
				# Bright afternoon sun, blue skylight under the grandstands
				# and humid haze over the far side of the campus.
				sun.light_color = Color("fff2e0")
				sun.light_energy = 1.84
				env.ambient_light_color = Color("d0e3fa")
				env.ambient_light_energy = .54
				env.fog_light_color = Color("c9dded")
				env.fog_density = .000123
				env.ssao_radius = 1.12
				env.ssao_intensity = 2.5
			elif id == Venues.BAKU:
				sun.light_color = Color("ffe8ce")
				env.fog_light_color = Color("dbdedc")
				env.fog_density = .000137
				env.ambient_light_color = Color("dce7fb")
				env.ambient_light_energy = .49
				env.ssao_radius = .91
				env.ssao_intensity = 2.72
			elif id in [Venues.SUZUKA, Venues.MONTREAL]:
				sky.set_shader_parameter("overcast", .72)
				sun.light_color = Color("f6f6f3")
				sun.light_energy = 1.19
				env.ambient_light_energy = .72
				env.ambient_light_color = Color("dce2ee")
				env.fog_density = .000092
			elif venue.slug == "shanghai":
				sun.light_energy = 1.52
				env.fog_density = .000089
				env.fog_light_color = Color("dad7cc")
				env.ambient_light_color = Color("e2e7ec")
				env.ambient_light_energy = .59
			elif id == Venues.MIAMI:
				sun.light_energy = 1.85
				env.ambient_light_color = Color("cceaff")
				env.ambient_light_energy = .55
				env.fog_density = .000068
		if id == Venues.SUZUKA:
			scenery.attraction = Night.ObservationWheel.new(
				city, Vector3(-129., 52., -295.), Vector3(-.804, 0., .595).normalized(), 720.
			)
		elif id == Venues.SPA:
			scenery.attraction = Night.ObservationWheel.new(
				city, Vector3(401., 49.4, 98.), Vector3(.88, 0., .48).normalized(), 600.
			)
		elif data.has("wheel"):
			scenery.attraction = Night.ObservationWheel.new(
				city, vec(data.wheel[0]), vec(data.wheel[1]).normalized(), 166.
			)
		scenery.setup(city, animate, venue)
	if study and not review:
		Lighting.install(self)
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


func apply_quality():
	screens.dirty = true
	var pixels := get_window().size
	var max_height: float = [1080, 800, 1080, 1600][profile]
	var cap := minf(1.0, max_height / sqrt(float(pixels.x) * pixels.y * 9 / 16))
	get_viewport().scaling_3d_scale = maxf(0.25, cap * (auto_scale if profile == 0 else 1.0))
	if forward_plus:
		env.ssao_enabled = profile >= 2 or (profile == 0 and auto_scale >= 0.9)
		if race.circuit == Venues.MONACO and not review:
			# Only the exit portal has nonzero density. All panes share it.
			env.volumetric_fog_enabled = profile >= 2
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
	# Keep the balcony rails and car shadow in the near cascades. The sun
	# is reused when switching circuits and reducing the quality setting.
	var fine_shadows := (
		race.circuit in Surface.DAYLIGHT_PROBES and samples != Viewport.MSAA_DISABLED
	)
	sun.directional_shadow_mode = (
		DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
		if fine_shadows
		else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	)
	sun.directional_shadow_blend_splits = fine_shadows
	sun.shadow_normal_bias = 1.18 if fine_shadows else 2.
	sun.shadow_bias = .065 if fine_shadows else .1
	if venue.has("park_sun") and camera.position.y > 160 and profile != 1:
		sun.directional_shadow_max_distance = maxf(400., camera.position.y * 2.28)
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
		if drive and not drive.can_quit():
			return
		store_camera()
		if race.api.active or race.api.changing_view:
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
	var up := Vector3.UP
	if not race.road.banking.is_empty():
		var station := floori(distance)
		var next := race.road.shift(station, 1)
		var a := race.road.at_station(station).basis.y
		up = a.slerp(race.road.at_station(next).basis.y, distance - station)
	camera.look_at(point_at(distance + 6), up)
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


func open_drive(id := -1, settings: Drive.SingleRace = null, warmup := false):
	if id == -1:
		if drive:
			return
		id = race.circuit if race.circuit in Drive.Catalog.entries else Venues.MONZA
	if id not in Drive.Catalog.entries or (drive and (not drive.paused or id == drive.track.id)):
		return
	if settings and (settings.roster.id != id or not settings.number):
		return
	if not campaigns:
		campaigns = Drive.Saves.new(preferences)
	# Carry the controller and local game choice across a circuit change.
	# A recorded challenge is opened only on an explicit selection.
	var controls = drive.controls if drive else null
	var dashboard = drive.take_dashboard() if drive else null
	var mode := "solo"
	if settings:
		mode = "solo" if warmup else "interactive"
	elif drive and drive.interactive:
		mode = "interactive"
	elif drive and drive.trial:
		mode = "trial"
	open_session(-1)
	var year := int(Drive.Catalog.entries[id].year)
	if race.circuit != id or architecture != Venues.era(id, year):
		load_city(id, {}, year)
	# An earlier replay may have registered this road to another season.
	race.road.fit = race.road.original_fit
	race.road.offset = race.road.original_offset
	benchmark.running = false
	hud.button_down = false
	hud.buttons.clear()
	hud.hover = ""
	hud.hide()
	drive = Drive.new()
	drive.campaigns = campaigns
	add_child(drive)
	drive.setup(self, race.road, tour_camera, preferences, controls, dashboard)
	if mode != "solo" or settings:
		drive.change_mode(mode, settings)
	elif not controls:
		drive.open_start()
	apply_quality()


func open_session(id: int):
	if drive:
		drive.close()
		remove_child(drive)
		drive.queue_free()
		drive = null
		select_view(preset)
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
	map_only = false
	placement = ""
	if id in calendar.names and race.circuit != id:
		load_city(id)
	get_viewport().disable_3d = id >= 0
	if id >= 0:
		screens.clear_mounts()
		race.start(id)
	use_camera()
	if id < 0:
		if race.circuit < 0:
			load_city(Venues.MONACO)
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


func place_camera(point: Vector2, at_turn := false):
	if not race.native:
		return
	var pos := race.road.world(point)
	var nearest := INF
	var height := 0.
	var index := -1
	for j in race.road.line.size():
		var p: Vector3 = race.road.line[j]
		var d := Vector2(p.x - pos.x, p.z - pos.z).length_squared()
		if d < nearest:
			nearest = d
			height = p.y
			index = j
	if at_turn and placement == "mount" and index >= 0:
		var road = race.road
		var across: Vector3 = road.tangent(index).cross(Vector3.UP).normalized()
		var eye: Vector3 = road.line[index] + across * (float(venue.get("width", 12.)) * .5 + 1.5)
		var mounted: Dictionary = road.session_point(eye)
		point = Vector2(mounted.x, mounted.y)
		pos = eye
	if index >= 0 and not race.road.banking.is_empty():
		var side := race.road.tangent(index).cross(Vector3.UP).normalized()
		height += race.road.elevation_delta(index, (pos - race.road.line[index]).dot(side))
	var i: int = screens.active
	var aim := placement == "aim"
	var item := {
		"x": point.x, "y": point.y, "z": (height + (.7 if aim else screens.heights[i])) * 10.
	}
	if aim:
		screens.aims[i] = item
	else:
		screens.mounts[i] = item
		screens.aims[i] = {}
	placement = ""
	map_only = false
	race.following = true
	screens.modes[i] = "trackside"
	race.update_selection()
	hud.queue_redraw()


func set_delay(value: int):
	screens.delay_ms = clampi(value, 0, 300000)
	screens.remember()


func act(action: String):
	if drive and action not in ["quality", "fullscreen"]:
		return
	if action == "drive":
		open_drive()
		return
	if action == "at_turn" and race.native and race.api.loaded:
		hud.menu.camera_action("mount_turn/" + str(race.motion.state.settings.selectedTurn))
		return
	if action == "map_only" and race.native:
		placement = ""
		map_only = not map_only
		screens.suspend()
		screens.dirty = true
		hud.queue_redraw()
		return
	if action.begins_with("overlay/") and race.api.loaded:
		var key := action.get_slice("/", 1)
		race.api.command(
			{"overlays": {key: not race.motion.state.settings.overlays.get(key, false)}}, true
		)
		return
	if action.begins_with("turn/") and race.api.loaded:
		var key := action.get_slice("/", 1)
		race.api.command(
			{"selectedTurn": null if race.motion.state.settings.selectedTurn == key else key}, true
		)
		return
	if action in ["notes", "cameras"] and race.api.loaded:
		hud.menu.open(action)
		return
	if action == "restart" and race.api.loaded and not race.api.live:
		race.api.command({"action": "reset"})
		return
	if action.begins_with("delay/") and race.api.live and race.api.loaded:
		var delay := clampi(screens.delay_ms + int(action.get_slice("/", 1)) * 1000, 0, 300000)
		set_delay(delay)
		return
	if action in ["sessions", "settings"]:
		hud.menu.open(action)
		return
	if action == "venue":
		if not race.api.active:
			var ids := calendar.ids()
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
			race.update_selection()
			free = false
			hud.queue_redraw()
		return
	if action in ["fairmont", "portrait", "profile_fairmont", "hairpin"]:
		if (
			race.api.live
			or race.api.race_id != Venues.MONACO
			or race.circuit != Venues.MONACO
			or not race.native
			or not race.api.loaded
			or race.api.busy
		):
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
		and action in ["prev", "next", "camera", "pod", "play", "speed", "lines", "back", "ahead"]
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
	if race.following and race.mode() == "orbit" and not screens.broadcast[screens.active]:
		screens.angles[screens.active] -= motion.x * .01
		screens.heights[screens.active] = clampf(
			screens.heights[screens.active] + motion.y * .05, .5, 100.
		)
		screens.dirty = true
		return
	var before := camera.basis.z * radius
	camera.rotation.y -= motion.x * 0.004
	camera.rotation.x = clampf(camera.rotation.x - motion.y * 0.004, -1.55, 1.55)
	translate_view(camera.basis.z * radius - before)


func zoom(factor: float):
	if race.following and race.mode() == "orbit" and not screens.broadcast[screens.active]:
		var i: int = screens.active
		screens.orbit_distance[i] = clampf(screens.orbit_distance[i] * factor, 2., 250.)
		screens.dirty = true
		return
	var new_radius := clampf(radius * factor, 0.4, 2600)
	translate_view(camera.basis.z * (new_radius - radius))
	radius = new_radius


func _unhandled_input(event):
	if drive:
		drive.handle(event)
		return
	if event is InputEventKey and event.pressed and not event.echo:
		var key: int = event.keycode
		if (
			not event.ctrl_pressed
			and key >= KEY_1
			and key <= KEY_9
			and (not race.api.active or race.native)
		):
			select_view(key - KEY_1)
		var commands := {
			KEY_LEFT: "prev",
			KEY_RIGHT: "next",
			KEY_SPACE: "play",
			KEY_H: "hide",
			KEY_SLASH: "help",
			KEY_G: "quality",
			KEY_N: "scenery",
			KEY_T: "speed",
			KEY_B: "race",
			KEY_F3: "drive",
			KEY_Z: "venue",
			KEY_C: "pod" if event.shift_pressed else "camera",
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
			KEY_2: "map_only" if event.ctrl_pressed else "",
			KEY_R: "restart" if event.shift_pressed else "reset",
			KEY_F11: "fullscreen",
			KEY_P: "settings"
		}
		if commands.has(key):
			act(commands[key])
		if key == KEY_ESCAPE:
			placement = ""
			if screens.enlarged and not hud.clean and not hud.help_open:
				act("expand")
			hud.clean = false
			hud.help_open = false
			hud.visible = true
			hud.queue_redraw()
	elif race.api.active and (not race.native or map_only):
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


func prepare_session():
	var state: Dictionary = race.motion.state
	if not race.api.loaded or not state.get("session"):
		return
	var key := (
		"%s/%s/%s/%d"
		% [state.id, state.session.key, state.geometryRevision, race.motion.cars.size()]
	)
	if race.prepared == key:
		return
	race.native = false
	race.clear_field()
	screens.suspend()
	var shape = state.get("geometry")
	if not shape or shape.points.size() < 3 or race.motion.cars.is_empty():
		race.prepared = key
		return
	var id := calendar.reference_id(state.session.get("circuit", ""), race.api.race_id)
	var year := int(str(state.session.get("start", "")).left(4))
	if id >= 0 and (race.circuit != id or architecture != Venues.era(id, year)):
		load_city(id, {}, year)
	if id >= 0:
		var fit: Dictionary
		if not race.api.live and race.api.race_id == id:
			fit = {"fit": race.road.original_fit, "offset": race.road.original_offset}
		else:
			fit = calendar.register(path, shape.points)
		if fit:
			race.road.fit = fit.fit
			race.road.offset = fit.offset
		else:
			id = -1
	if id < 0:
		load_city(-1, calendar.fallback(shape))
	race.activate_scene(year)
	race.prepared = key
	use_camera()


func _process(delta):
	if drive:
		drive.update(delta)
		if not drive.paused:
			sample_performance(delta)
		scenery.present(drive.car.running_time)
		return
	if race.api.active:
		prepare_session()
		var api = race.api
		if (
			api.live
			and not api.busy
			and not api.motion.state.is_empty()
			and api.motion.state.settings.liveDelayMs != screens.delay_ms
		):
			api.command({"liveDelayMs": screens.delay_ms}, true)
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
		if race.native and not map_only:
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
