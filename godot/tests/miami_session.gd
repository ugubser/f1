extends "daylight_session.gd"
## Three laps through the normal offline Miami controls including the
## through-pit timing line. No replay, injected progress or wheel settings.


func run():
	if not await street_grid(MIAMI, 57, 2, 20, 20):
		quit(1)
		return
	check(dry.get_shader_parameter("road_style") == Surface.Finish.MIAMI, "Generic street surface")
	check(not dry.get_shader_parameter("daylight_skyline"), "Loaded panoramas on a dry grid")
	check_shadow(true)
	await service_lap()
	if drive.paused:
		await next_weather()
		await storm_lap()
	if not movie:
		await release_circuit()
		check_shadow(true)
	viewer.queue_free()
	await process_frame
	print("Miami session • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))


func service_lap():
	var sim := event.sim
	check(sim.player.box == 322 and sim.pit.requested == 1, "Ferrari stop")
	await show("setup", 1.)
	await lights(movie)
	await section("launch", 2.35)
	check(sim.board.player.laps == 0 and not drive.car.lap.opening, "Counted opening stripe")
	key(KEY_Q)
	await section("field", 1.5)
	key(KEY_Q, false)
	await drive_to(1, 252.)
	await section("fountain", 5.)
	await drive_to(1, 1280.)
	await section("marina", 7.)
	key(KEY_C)
	await drive_to(1, 2895.)
	await section("beach", 6.)
	await drive_to(1, 3285.)
	await section("chicane", 8.)
	key(KEY_C)
	if drive.onboard:
		key(KEY_C)
	await drive_to(1, 3487.)
	await section("turnpike", 6.)
	await drive_to(1, 4700.)
	await section("hairpin", 5.)
	await drive_to(1, 4960.)
	await visit_garage()
	check(drive.car.lap.next == 1, "T1 bypass must not earn T2")
	check(event.crew.camera_side < 0., "Camera inside the garage")
	await section("rejoin", 3.)
	await drive_to(2, 5165.)
	await section("stadium", 5.)
	await drive_to(3, 5150.)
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
	await storm_grid()
	await lights(false)
	await reach(3.)
	await section("storm-launch", 2.)
	await drive_to(1, 1355.)
	key(KEY_C, true, true)
	await section("wet-marina", 6.)
	var fx := event.weather_view
	check(fx.rain.visible and fx.lens.visible and fx.sound.playing, "No onboard rain")
	await drive_to(1, 3326.)
	await section("wet-ramp", 7.)
	key(KEY_C)
	if drive.onboard:
		key(KEY_C)
	await drive_to(1, 3525.)
	await section("wet-exit", 5.)
	await finish_storm()
