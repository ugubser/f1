extends "street_session.gd"
## Exercise the Strip through normal controls. No network,
## injected coordinates, progress or changes to actual wheel settings.


func run():
	if not await street_grid(VEGAS, 50, 4, 19, 34, 290):
		quit(1)
		return
	await service_lap()
	if drive.paused:
		await next_weather()
		await night_lap()
	if not movie:
		await release_circuit()
	viewer.queue_free()
	await process_frame
	print("Las Vegas session • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))


func service_lap():
	var sim := event.sim
	await show("setup", 1.)
	await lights(movie)
	await section("launch", 2.75)
	check(sim.board.player.laps == 0 and not drive.car.lap.opening, "Counted launch")
	check(sim.board.order.back().number == 43 and sim.board.field[43].queued, "Wrong pit start")
	key(KEY_Q)
	await section("field", 1.5)
	key(KEY_Q, false)
	await drive_to(1, 210.)
	await section("plaza", 5.)
	key(KEY_C)
	await drive_to(1, 1320.)
	await section("koval", 6.4)
	await drive_to(1, 1940.)
	await section("sphere", 6.)
	check(not sim.board.field[43].pit, "Stranded pit starter")
	key(KEY_C)
	await drive_to(1, 2970.)
	await section("sands", 4.)
	await drive_to(1, 3690.)
	await section("boulevard", 6.)
	await drive_to(1, 4960.)
	await section("harmon", 4.)
	await drive_to(1, 5845.)
	await visit_garage()
	check(drive.car.lap.next == 2, "Wrong gate after leaving the pit lane")
	await section("rejoin", 3.)
	await drive_to(2, 1985.)
	key(KEY_C, true, true)
	await section("behind-sphere", 4.)
	key(KEY_C)
	if drive.onboard:
		key(KEY_C)
	await drive_to(3, 5800.)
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


func night_lap():
	await choose("weather/3")
	var fx := event.weather_view
	check(fx.night and fx.road and fx.depth and fx.asphalt.size() == 104, "Missing wet boulevard")
	var banks: ImageTexture = fx.road.get_shader_parameter("street_lights")
	var strip: Texture2D = fx.road.get_shader_parameter("strip_skyline")
	check(banks.get_width() == 6155, "LED positions")
	check(strip and strip.get_width() == 256 and strip.get_height() == 8192, "Panoramas")
	if DisplayServer.get_name() != "headless":
		var samples := banks.get_image()
		for i in [17, 800, 1623, 1960, 3151, 4232, 4782, 5531]:
			var light := samples.get_pixel(i, 0)
			var truss := Vector3(light.r, light.g, light.b)
			var line: Vector3 = drive.track.road.line[i]
			var across: Vector3 = drive.track.road.tangent(i).cross(Vector3.UP).normalized()
			check(light.a == 1. and absf(truss.y - line.y - 9.22) < .1, "Missing LED bank")
			var side := -1. if i in [800, 1623] else 1.
			check(side * across.dot(truss - line) > 1., "Wrong truss side")
	check(not fx.sky.get_shader_parameter("bay") and fx.storm > .6, "Wrong night sky")
	check(viewer.sun.light_energy < energy and viewer.env.ambient_light_energy < .2, "Daylight")
	check_road()
	check_tread("WET")
	await lights(false)
	await reach(3.)
	await section("storm-launch", 2.)
	key(KEY_C)
	await drive_to(1, 800.)
	await section("storm-onboard", 3.)
	check(fx.rain.visible and fx.lens.visible and fx.sound.playing, "No rain on the onboard")
	await drive_to(1, 1400.)
	key(KEY_H)
	await section("storm-sphere", 6.)
	key(KEY_H)
	key(KEY_C, true, true)
	await drive_to(1, 1990.)
	await section("wet-pod", 4.5)
	key(KEY_C)
	if drive.onboard:
		key(KEY_C)
	await drive_to(1, 4010.)
	await section("wet-strip", 7.)
	check_road()
	check(fx.field.spray.emitters[16].visible, "No player spray")
	var scene_time: float = fx.road.get_shader_parameter("scene_seconds")
	check(
		scene_time > 0. and scene_time == dry.get_shader_parameter("scene_seconds"), "Skyline clock"
	)
	drive.pause()
	await process_frame
	check(fx.road.get_shader_parameter("scene_seconds") == scene_time, "Sphere moved on pause")
