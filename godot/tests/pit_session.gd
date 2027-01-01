extends "interactive.gd"
## Drive the full ten-lap race with ordinary setup actions and a full lever.
## The film keeps selected sections at 60 Hz. Skipped frames still simulate
## every car and every timing gate, using the same 120 Hz physics.
var cues := {}
var shots := {}
var film_start := 0


func frame_label(label: String):
	if movie:
		print("Chapter • ", Engine.get_process_frames() - film_start, " • ", label)


func setup():
	await open_single()
	event = drive.interactive
	await choose("distance/3")
	await choose("plan/2")
	check(event.sim.pit.requested == 2, "Last available lap not clickable")
	await choose("plan/1")
	await choose("plan/0")
	check(event.sim.pit.requested == 0, "Could not cancel L1")
	await choose("distance/10")
	check(event.board.distance == 10 and event.sim.player.stint.wear_rate == 5.3, "Wrong wear rate")
	await choose("start_set/SOFT")
	check_set("SOFT")
	await choose("start_set/MEDIUM")
	check_set("MEDIUM")
	await choose("next_set/MEDIUM")
	key(KEY_T)
	check(event.sim.pit.next_tyre == "HARD", "Tyre shortcut")
	await choose("plan/4")
	await choose("plan/5")
	await choose("plan/4")
	check(event.sim.pit.requested == 4, "Pre-race strategy not set")
	key(KEY_P)
	check(not event.sim.pit.requested, "Cancel before start")
	frame_label("Choose the tyres and pit lap")
	await show("strategy", 1.1)
	await choose("plan/4")
	await show("plan", 2.1)
	frame_label("Lights out")
	await lights(true)


func check_set(name_of_set: String):
	var tint: Color = Event.TYRES[name_of_set]
	check(event.sim.player.compound == name_of_set, "Player set")
	check(drive.model.material_override.get_shader_parameter("compound") == tint, "Chassis marking")
	for axle in drive.track.vehicle.axles[drive.model]:
		var tyre = axle.pivot.get_child(0)
		check(
			tyre.material_override.get_shader_parameter("compound") == tint,
			"Wrong sidewall on " + str(tyre.name)
		)


func check_release_post():
	var post: MeshInstance3D = event.crew.get_node("ReleasePost")
	check(post.position.z * event.crew.camera_side < -2.5, "Release post blocks service")
	check(post.position.z * drive.track.service_offset > 0., "Post on the fast lane side")


func pause_in_box():
	check_release_post()
	var crew := event.crew
	var pit := event.sim.pit
	check(crew.lift > .055 and crew.visible and crew.teams.size() == 4, "Jacks or crew missing")
	check(crew.red.visible and not crew.green.visible, "Released early")
	for team in crew.teams:
		check(not team.wheel.visible and team.fresh.visible and team.old.visible, "Wheel exchange")
		check(
			team.fresh.material_override.get_shader_parameter("compound") == Event.TYRES.HARD,
			"Spare colour"
		)
		check(
			team.old.material_override.get_shader_parameter("compound") == Event.TYRES.MEDIUM,
			"Take-off colour"
		)
	var body: Transform3D = drive.model.transform
	var at := event.sim.tick
	var remaining := pit.service_left
	var timer := event.sim.car.running_time
	var model: Transform3D = crew.teams[0].old.transform
	check(drive.views.service_view() and not drive.views.show_mirror(), "Chase did not cut")
	key(KEY_C)
	check(
		drive.onboard and not drive.views.service_view() and not drive.views.show_mirror(),
		"Onboard lamp obscured"
	)
	await show("cockpit-stop")
	key(KEY_Q)
	check(drive.views.rear, "Rear unavailable")
	key(KEY_Q, false)
	key(KEY_C)
	key(KEY_H)
	await show("pit-clean")
	key(KEY_H)
	key(KEY_ESCAPE)
	check(
		drive.paused and not event.tools.playing and not drive.sound.motor.playing,
		"Paused service audible"
	)
	await show("pit-pause")
	key(KEY_R)
	key(KEY_T)
	key(KEY_P)
	check(
		pit.locked and pit.next_tyre == "HARD" and event.board.recoveries == 0,
		"Skipped pit or changed call"
	)
	await choose("views")
	await choose("mark/2")
	check(crew.teams[0].wheel.visible and not crew.visible, "Preview missing wheels")
	for i in 20:
		drive.update(.125)
	await choose("views")
	check(not crew.teams[0].wheel.visible and crew.visible, "Preview left wheels installed")
	check(
		drive.model.transform == body and model == crew.teams[0].old.transform,
		"Preview moved the crew"
	)
	check(
		(
			event.sim.tick == at
			and timer == event.sim.car.running_time
			and pit.service_left == remaining
		),
		"Service clock advanced"
	)
	key(KEY_SPACE)
	check(not drive.paused and not drive.onboard, "Resume during stop")


func observe():
	var sim := event.sim
	var pit := sim.pit
	var crew := event.crew
	if not pit.in_lane:
		return
	if event.tools.playing:
		if event.tools.stream == event.tools.socket:
			cues["off" if event.tools.pitch_scale < 1. else "on"] = true
		elif event.tools.stream == event.tools.release:
			cues["go"] = true
	var shot := ""
	if pit.index > 773.:
		shot = "blend"
	elif pit.index > 643.:
		shot = "pit-exit"
	elif pit.index > 345.:
		shot = "green"
	elif pit.visit.release_time > 0. and sim.car.speed > 1.:
		shot = "release"
	elif pit.driver.stopped:
		var dt := sim.car.running_time - pit.visit.box_time
		if dt > 2.12:
			shot = "lock"
		elif dt > 1.04:
			shot = "service"
		elif dt > .25:
			shot = "gun"
	elif pit.index >= 284.:
		shot = "stripe"
	elif pit.index > 163.:
		shot = "limiter"
	elif pit.index > 45.:
		shot = "entry"
	if not shot or shots.has(shot):
		return
	shots[shot] = true
	if shot == "entry":
		check(pit.locked and not drive.onboard and sim.player.visits == 0, "Entry")
		key(KEY_P)
		key(KEY_T)
		check(pit.next_tyre == "HARD" and pit.locked, "Changed plan after commit")
	if shot == "limiter":
		check(pit.limited and sim.car.speed <= 80. / 3.6 + .001, "Limiter")
		key(KEY_C)
	if shot == "stripe":
		check(
			sim.car.lap.number == 5 and sim.board.player.laps == 4 and not pit.visit.box_time,
			"Timing"
		)
		frame_label("Ferrari pit box")
		key(KEY_C)
	if shot == "service" and not movie:
		await pause_in_box()
	if shot == "release":
		check(
			crew.green.visible and not crew.red.visible and not crew.lift, "Jack or release light"
		)
		check_set("HARD")
		check(sim.player.stint.remaining == 100 and sim.player.stint.state() == "COLD", "Out lap")
	if shot == "green":
		check(not drive.views.service_view(), "Camera stayed in the garage")
	if shot == "pit-exit":
		check(not pit.limited, "Limiter after exit")
	await show(shot)


func play():
	var sim := event.sim
	var race_start := sim.time
	var called := false
	var approach := false
	var blend := false
	var finish := false
	for frame in range(24000):
		var t := sim.time
		# Use the car's position so a faster team still gets to cancel the
		# call before the pit decision line and see the release at 60 Hz.
		var near_entry := (
			sim.player.row.laps == 3 and sim.player.station >= sim.course.track.pit_in - 500
		)
		var final_straight := (
			sim.player.row.laps == 9 and sim.player.station > sim.course.length - 510
		)
		var live := t < 5.75 or near_entry or sim.pit.in_lane or final_straight
		if near_entry and not approach:
			approach = true
			if not movie:
				await choose("pit")
				check(not sim.pit.requested, "In-race cancel button")
				await choose("pit")
				check(sim.pit.requested == 4, "In-race box button")
			frame_label("Lap four · Pit entry")
			await show("approach")
		if sim.pit.in_lane and sim.pit.index > 600. and not blend:
			blend = true
			frame_label("Exit and cold tyres")
		if final_straight and not finish:
			finish = true
			frame_label("Chequered flag")
		drive.controls.value = Vector3.UP
		drive.controls.lever_demand = 1.
		drive.advance(1. / 60. if live else .125, Vector3.UP, false)
		if live:
			viewer.scenery.present(sim.car.running_time)
			drive.panel.queue_redraw()
			if movie:
				await process_frame
		if not called and t > 2.:
			called = true
			await show("lap-one")
		if sim.pit.in_lane:
			await observe()
		if drive.paused or sim.time - race_start > 1180.:
			break
	check(event.finished and drive.paused and sim.board.player.laps == 10, "Player did not finish")
	check(approach and blend and finish and shots.size() == 10, "Unseen phases " + str(shots))
	check(cues.size() == 3, "Missing tool cues " + str(cues))
	check(
		sim.player.visits == 1 and not sim.pit.in_lane and not event.crew.visible,
		"Lane still active"
	)
	check(
		sim.pit.visit and sim.pit.visit.lap == 4 and sim.pit.visit.remaining > 0,
		"Wrong stop history"
	)
	check(sim.board.invalid_laps == 0 and sim.board.recoveries == 0, "Stop invalidated lap")
	check(not viewer.race.api.active and viewer.race.api.generation == 0, "Opened a recording")
	var clock := sim.car.running_time
	for i in 200:
		if sim.finished:
			break
		drive.update(1. / 60.)
		if movie:
			await process_frame
	check(
		sim.finished and sim.board.classified == 20 and clock == sim.car.running_time, "Finishing"
	)
	await show("result", 3.2)
	print(
		"Strategy flag • P",
		sim.board.position,
		" • ",
		sim.board.player.end_ms,
		" ms • ",
		shots.keys()
	)
	await choose("restart")
	check(not sim.pit.visit and not sim.pit.requested and not event.crew.visible, "Return to grid")
	check_set("MEDIUM")
	await choose("solo")
	check(
		drive.rubber == drive.MEDIUM and drive.car.tyres.condition == 1.,
		"Race tyres leaked to Solo"
	)
	await open_single()
	event = drive.interactive


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	viewer.open_drive()
	drive = viewer.drive
	drive.controls.select(-1)
	await process_frame
	film_start = Engine.get_process_frames()
	await setup()
	await play()
	await leave()
	viewer.queue_free()
	await process_frame
	print("Pit session • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))
