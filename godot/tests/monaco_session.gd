extends "weather_session.gd"
## Monaco 2024 through the offline Drive controls. No preset poses, clock
## jumps or injected flags. --film records selected stretches at 60 fps.
const MONACO := 9523
const MONZA := 9590


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	drive = viewer.drive
	if not drive or drive.track.id != MONACO:
		push_error("Run with -- --drive Monaco")
		quit(1)
		return
	drive.controls.select(-1)
	if drive.sound.muted:
		drive.action("mute")
	await process_frame
	original = viewer.env
	energy = viewer.sun.light_energy
	for mesh in viewer.city.get_children():
		if mesh.name.begins_with("Surfaces"):
			road = mesh
			dry = mesh.material_override
			break
	film_start = Engine.get_process_frames()
	await choose("interactive")
	event = drive.interactive
	check(event and drive.paused and not drive.started, "Interactive setup")
	check(event.paint.count == 20 and event.models.size() == 19, "Monaco grid")
	check(event.board.position == 1 and event.board.order[0].number == 16, "Pole")
	check(event.lights.screens.size() == drive.track.panels.size(), "Wrong trackside panels")
	await choose("distance/78")
	check(event.board.distance == 78 and event.board.full == 78, "Full Monaco distance")
	drive.action("distance/53")
	check(event.board.distance == 78, "Accepted another track’s lap count")
	await show("full")
	await choose("distance/10")
	await choose("plan/4")
	check(event.sim.pit.requested == 4 and event.sim.player.stint.wear_rate == 7.8, "Strategy")
	await show("strategy")
	await choose("distance/3")
	await choose("plan/1")
	await service_lap()
	if drive.paused:
		await grid()
		await rain_lap()
	if not movie:
		await release_circuit()
	viewer.queue_free()
	await process_frame
	print("Monaco session • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))


func section(label: String, seconds: float):
	frame_label(label)
	if movie:
		for i in roundi(seconds * 60.):
			await step(true)
	else:
		viewer.scenery.present(event.sim.time)
		await show(label)
		for i in roundi(seconds * 8.):
			await step(false)


func drive_to(lap: int, station: float):
	var sim := event.sim
	var target := (lap - 1) * sim.course.length + station
	for i in 1700:
		if sim.player.row.progress >= target or drive.paused:
			break
		await step(false)
	check(sim.player.row.progress >= target, "Did not reach L%d at %d" % [lap, station])


func service_lap():
	var sim := event.sim
	var pit := sim.pit
	check(pit.requested == 1 and sim.board.distance == 3, "Stop not booked")
	frame_label("Monaco 2024")
	await show("setup", 1.3)
	await lights(movie)
	await section("launch", 1.8)
	key(KEY_Q)
	await section("field", 1.9)
	key(KEY_Q, false)
	await section("sainte-devote", 4.6)
	check(sim.board.player.laps == 0 and not drive.car.lap.opening, "Counted opening stripe")
	await drive_to(1, 935.)
	key(KEY_C, true, true)
	await section("mirabeau", 4.2)
	await drive_to(1, 1150.)
	await section("fairmont", 6.2)
	key(KEY_C)
	if drive.onboard:
		key(KEY_C)
	await drive_to(1, 2425.)
	await section("pool", 4.)
	await drive_to(1, 2825.)
	await section("rascasse", 3.)
	var seen := {}
	var top := 0.
	for i in 4600:
		if drive.paused or (pit.visit and not pit.in_lane):
			break
		var j := pit.index
		var live := j < 56. or (j > 159. and j < 219.) or j > 592.
		if pit.in_lane:
			var label := ""
			if pit.limited:
				top = maxf(top, drive.car.speed)
			if pit.driver.stopped:
				if sim.time > pit.visit.work_time + 1.:
					label = "service"
			elif j < 44.:
				label = "turn-in"
			elif j > 100. and not pit.visit.fitted:
				label = "limiter"
			elif j > 210. and j < 214.:
				label = "release"
			elif j > 400. and j < 415.:
				label = "pit-straight"
			elif j > 520. and j < 580.:
				label = "pit-exit"
			elif j > 626.:
				label = "merge"
			if label and not seen.has(label):
				seen[label] = true
				frame_label(label)
				await show(label)
				if label == "service":
					var pos := sim.player.pose(drive.track).origin
					check(pos.distance_to(event.crew.position) < .1, "Parked outside service bay")
					check(event.crew.closeup and event.crew.lift > .04, "No wheel change")
					check(pit.limited and pit.locked and not drive.car.speed, "Service interlock")
				if label == "limiter":
					key(KEY_P)
					key(KEY_T)
					check(pit.requested == 1 and pit.next_tyre == "HARD", "Changed locked stop")
		await step(live)
	print("Pit views ", seen.keys(), " • peak ", top * 3.6, " km/h")
	check(seen.size() == 7 and top <= 60.001 / 3.6 and top > 16., "Missing service phase")
	check(sim.player.visits == 1 and sim.player.compound == "HARD", "Did not fit hards")
	check(sim.board.player.laps == 1 and not sim.board.invalid_laps, "Incorrect pit crossing")
	await section("beau-rivage", 2.6)
	await drive_to(2, 1010.)
	key(KEY_C)
	await section("traffic", 5.)
	check(not event.nearby.is_empty(), "No rivals near the returning car at Mirabeau")
	key(KEY_C)
	await drive_to(3, 1890.)
	await section("nouvelle", 7.5)
	check(not event.nearby.is_empty(), "Lost the field at the chicane")
	await drive_to(3, 3100.)
	frame_label("classification")
	for i in 150:
		if drive.paused:
			break
		await step(false)
	check(not sim.board.recoveries and not sim.board.invalid_laps, "Invalid finish")
	if event.finished:
		await finish("classification")
	else:
		check(false, "Stopped before finish")


func rain_lap():
	await choose("weather/2")
	var sim := event.sim
	var fx := event.weather_view
	check_road()
	check_tread("INTERMEDIATE")
	await lights(false)
	await drive_to(1, 1240.)
	key(KEY_C, true, true)
	await section("wet-portier", 3.)
	check(fx.rain.visible and fx.lens.visible and fx.sound.playing, "Missing rain")
	check(fx.field.spray.emitters[16].visible, "Missing spray")
	await drive_to(1, 1380.)
	await section("tunnel-entry", 4.)
	await drive_to(1, 1610.)
	check(not fx.rain.visible and not fx.lens.visible, "Indoor rain")
	check(not fx.sound.playing and not fx.sound.rush.playing, "Indoor water audio")
	check(not fx.field.spray.emitters[16].visible, "Indoor tyre spray")
	check(sim.player.stint.water == 0. and sim.weather.rain > .3, "Dry tunnel")
	check_road()
	await show("tunnel")
	await drive_to(1, 1730.)
	await section("tunnel-exit", 4.2)
	await drive_to(1, 1930.)
	check(fx.rain.visible and fx.lens.visible and fx.sound.playing, "Still under cover")
	check(sim.player.stint.water > .1 and fx.field.spray.emitters[16].visible, "No wet exit")
	await section("wet-chicane", 4.)
	drive.pause()


func release_circuit():
	var wet := event.weather_view
	var holder = drive.controls
	var car = drive.model
	await choose("circuit/%d" % MONZA)
	check(viewer.drive == drive and drive.pending_circuit == MONZA, "Accidental race loss")
	await show("switch")
	await choose("circuit/%d" % MONZA)
	await process_frame
	drive = viewer.drive
	check(not is_instance_valid(wet) and not is_instance_valid(car), "Leaked wet circuit")
	check(drive.track.id == MONZA and drive.interactive and drive.controls == holder, "Monza")
	check(
		drive.interactive.board.position == 4 and not drive.interactive.weather_view, "Leaked grid"
	)
	await choose("distance/53")
	check(drive.interactive.board.distance == 53, "Monza GP distance")
	await choose("circuit/%d" % MONACO)
	await process_frame
	drive = viewer.drive
	check(drive.track.id == MONACO and drive.controls == holder, "Monaco return")
	check(not viewer.race.api.active and not viewer.race.models, "Opened replay from local mode")
	await choose("solo")
	await show("dry-again")
	check(not drive.interactive and not drive.model.has_node("WheelSpray"), "Leaked event")
