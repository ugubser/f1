extends "street_session.gd"
## Exercise the Marina Bay venue through normal controls. No network,
## injected coordinates, progress or changes to actual wheel settings.


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	drive = viewer.drive
	if not drive or drive.track.id != SINGAPORE:
		push_error("Use -- --drive Singapore")
		quit(1)
		return
	drive.controls.select(-1)
	if drive.sound.muted:
		drive.action("mute")
	await process_frame
	original = viewer.env
	energy = viewer.sun.light_energy
	for node in viewer.city.get_children():
		if node.name.begins_with("Boulevard"):
			road = node
			dry = road.material_override
			break
	film_start = Engine.get_process_frames()
	var materials: int = viewer.scenery.materials.size()
	await choose("interactive")
	event = drive.interactive
	check(event.paint.count == 20 and event.models.size() == 19, "Incomplete grid")
	check(event.board.position == 9 and event.board.order[8].number == 16, "Player grid slot")
	check(event.lights.screens.size() == 31, "Marshal panels")
	check(viewer.venue.night and viewer.lights.get_child_count() >= 270, "Missing floodlights")
	for car in event.models.values() + [drive.model]:
		var shell: ShaderMaterial = car.material_override
		check(
			shell.get_shader_parameter("night") and shell.get_shader_parameter("bay"), "Day paint"
		)
		check(car.kit.parts[0].material_override.get_shader_parameter("night"), "Day cockpit")
	await choose("distance/62")
	drive.action("distance/78")
	check(event.board.full == 62 and event.board.distance == 62, "Full Singapore distance")
	await show("full")
	await choose("distance/10")
	await choose("plan/4")
	check(event.sim.pit.requested == 4 and event.sim.player.stint.wear_rate == 6.2, "Strategy")
	await show("strategy")
	await choose("distance/3")
	await choose("plan/1")
	await service_lap()
	if drive.paused:
		await grid()
		if not movie:
			await controls_and_rain()
			check(viewer.scenery.materials.size() == materials, "Weather material leaked")
			await fog()
			await choose("weather/0")
			check_dry()
		await night_lap()
	if not movie:
		await release_circuit()
	viewer.queue_free()
	await process_frame
	print("Singapore session • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))


func service_lap():
	var sim := event.sim
	await show("setup", 1.)
	await lights(movie)
	await section("launch", 2.75)
	check(sim.board.player.laps == 0 and not drive.car.lap.opening, "Counted launch")
	key(KEY_Q)
	await section("field", 1.)
	key(KEY_Q, false)
	await drive_to(1, 257.)
	await section("sheares", 4.)
	key(KEY_C)
	await drive_to(1, 1150.)
	await section("raffles", 3.)
	await drive_to(1, 2710.)
	await section("anderson", 5.2)
	key(KEY_C)
	await drive_to(1, 2880.)
	await section("fullerton", 5.)
	await drive_to(1, 4010.)
	await section("bayfront", 3.6)
	await drive_to(1, 4490.)
	await visit_garage()
	check(drive.car.lap.next == 2, "Missed the two pit exit gates")
	await section("rejoin", 3.)
	await drive_to(2, 1750.)
	key(KEY_C, true, true)
	await section("stamford", 3.)
	key(KEY_C)
	if drive.onboard:
		key(KEY_C)
	await drive_to(3, 4510.)
	await section("flyer", 4.)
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
	check(fx.night and fx.road and fx.depth and fx.asphalt.size() >= 62, "Missing wet boulevard")
	var banks: ImageTexture = fx.road.get_shader_parameter("marina_lights")
	check(banks.get_width() == 4864, "LED positions")
	if DisplayServer.get_name() != "headless":
		var samples := banks.get_image()
		for i in [15, 1160, 2648, 2820, 3110, 4720]:
			var light := samples.get_pixel(i, 0)
			var truss := Vector3(light.r, light.g, light.b)
			if i == 2820:
				check(is_zero_approx(light.a), "Phantom lamps on Anderson Bridge")
			else:
				var line: Vector3 = drive.track.road.line[i]
				var across: Vector3 = drive.track.road.tangent(i).cross(Vector3.UP).normalized()
				check(absf(truss.y - line.y - 9.533) < .1, "Wrong bank height")
				var wall_side := 1. if i in [15, 2648, 4720] else -1.
				check(wall_side * across.dot(truss - line) > 1., "Wrong floodlight side")
	check(fx.sky.get_shader_parameter("bay") and fx.storm > .6, "Dry or daylight sky")
	check(viewer.sun.light_energy < energy and viewer.env.ambient_light_energy < .2, "Daylight")
	check_road()
	check_tread("WET")
	await lights(false)
	await reach(3.)
	await section("storm-launch", 2.)
	key(KEY_C)
	await drive_to(1, 660.)
	await section("storm-onboard", 3.)
	check(fx.rain.visible and fx.lens.visible and fx.sound.playing, "No rain on the onboard")
	await drive_to(1, 1060.)
	key(KEY_H)
	await section("storm-clean", 3.4)
	key(KEY_H)
	key(KEY_C, true, true)
	await drive_to(1, 1610.)
	await section("wet-pod", 3.6)
	key(KEY_C)
	if drive.onboard:
		key(KEY_C)
	await drive_to(1, 2405.)
	await section("wet-padang", 3.)
	check_road()
	check(fx.field.spray.emitters[16].visible, "No player spray")
	drive.pause()
