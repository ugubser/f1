extends "street_session.gd"
## Three laps through the normal offline Baku controls including the
## through-pit timing line. No replay, injected progress or wheel settings.
const Surface = preload("res://visuals/surface.gd")


func run():
	if not await street_grid(BAKU, 51, 1, 18, 34):
		quit(1)
		return
	check(dry.get_shader_parameter("road_style") == Surface.Finish.BAKU, "Generic street surface")
	check(not dry.get_shader_parameter("baku_skyline"), "Loaded panoramas on a dry grid")
	check_shadow(true)
	check_bay()
	await service_lap()
	if drive.paused:
		await next_weather()
		await storm_lap()
	if not movie:
		await release_circuit()
		check_shadow(true)
	viewer.queue_free()
	await process_frame
	print("Baku session • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))


func check_shadow(detailed: bool):
	var sun: DirectionalLight3D = viewer.sun
	check(
		(sun.directional_shadow_mode == DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS) == detailed,
		"Daylight shadow profile"
	)
	check(sun.directional_shadow_blend_splits == detailed, "Cascades")


func check_bay():
	var water := 0
	for mesh in viewer.scenery.batches:
		if not mesh.name.begins_with("Sea"):
			continue
		water += 1
		var sea: ShaderMaterial = viewer.scenery.batches[mesh]
		check(sea.get_shader_parameter("caspian"), "Animated Caspian")
		check(mesh.mesh.surface_get_material(0).get_shader_parameter("caspian"), "Static Caspian")
	check(water > 0, "Missing bay")


func service_lap():
	var sim := event.sim
	check(sim.player.box == 320 and sim.pit.requested == 1, "Ferrari stop")
	await show("setup", 1.)
	await lights(movie)
	await section("launch", 2.35)
	check(sim.board.player.laps == 0 and not drive.car.lap.opening, "Counted opening stripe")
	for number in [44, 31]:
		var row := sim.board.field[number] as Object
		check(row.queued and row.pit, "Pit starter on the grid")
	key(KEY_Q)
	await section("field", 1.5)
	key(KEY_Q, false)
	await drive_to(1, 201.)
	await section("azadliq", 5.)
	await drive_to(1, 1320.)
	for number in [44, 31]:
		check(not sim.board.field[number].pit, "Stranded pit starter")
	await section("bulbul", 4.)
	await drive_to(1, 2385.)
	await section("old-town", 5.)
	key(KEY_C)
	await drive_to(1, 2595.)
	await section("castle", 9.6)
	key(KEY_C)
	if drive.onboard:
		key(KEY_C)
	await drive_to(1, 3570.)
	await section("downhill", 5.5)
	await drive_to(1, 4435.)
	await section("boulevard", 4.)
	await drive_to(1, 5550.)
	await visit_garage()
	check(drive.car.lap.next == 1, "Wrong gate after leaving the pit lane")
	await section("rejoin", 3.)
	await drive_to(2, 2653.)
	await section("climb", 7.)
	await drive_to(3, 5760.)
	await section("finish", 5.)
	for i in 250:
		if drive.paused:
			break
		await step(false)
	check(not sim.board.recoveries and not sim.board.invalid_laps, "Invalid finish")
	if event.finished:
		await finish("classification")
	else:
		check(false, "Stopped before finish")


func storm_lap():
	await choose("weather/3")
	var fx := event.weather_view
	check(not fx.night and fx.road and fx.depth and fx.asphalt.size() > 1000, "Wet streets")
	var atlas: Texture2D = fx.road.get_shader_parameter("baku_skyline")
	check(atlas and atlas.get_size() == Vector2(512, 8192), "Skyline atlas")
	check(viewer.sun.light_energy < energy and fx.storm > .6, "Missing storm light")
	check_road()
	check_tread("WET")
	await lights(false)
	await reach(3.)
	await section("storm-launch", 2.)
	await drive_to(1, 2355.)
	key(KEY_C, true, true)
	await section("wet-gates", 4.5)
	check(fx.rain.visible and fx.lens.visible and fx.sound.playing, "No rain on the onboard")
	await drive_to(1, 2610.)
	await section("wet-castle", 7.5)
	key(KEY_C)
	if drive.onboard:
		key(KEY_C)
	await drive_to(1, 4120.)
	await section("wet-boulevard", 5.)
	check_road()
	check(fx.field.spray.emitters[16].visible, "No player spray")
	if not movie:
		viewer.set_quality(1)
		check_shadow(false)
		check(not viewer.env.ssr_enabled, "Screen-space reflections on Low")
		check(fx.road.get_shader_parameter("baku_skyline") == atlas, "Lost offscreen reflections")
		await show("wet-light")
		viewer.set_quality(3)
		check_shadow(true)
	drive.pause()
	await process_frame
