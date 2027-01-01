extends "pit_session.gd"
## Exercise race control through the actual Drive controls and rendered HUD.
## The lap-one penalty is earned by braking late. There is no injected event
## or test-only rule in the game. --film captures selected stretches at 60 Hz.
const Director = preload("res://drive/racing/director.gd")
const PHASE = Director.Phase
const DRILL = Director.Drill
const Ruling = preload("res://drive/racing/ruling.gd")
const Messages = preload("res://drive/racing/messages.gd")


func step(live: bool, focus_escort := false, steer := 0.):
	var sim := event.sim
	drive.controls.value = Vector3(steer, 1., 0.)
	drive.controls.lever_demand = 1.
	drive.advance(1. / 60. if live else .125, drive.controls.value, false)
	if not live:
		return
	viewer.scenery.present(sim.time)
	if focus_escort and event.escort.visible:
		# A test camera alongside the moving escort for inspection.
		var pose := event.escort.transform
		drive.camera.fov = 41.
		drive.camera.position = pose * Vector3(6., 2., -4.7)
		drive.camera.look_at(pose * Vector3(.1, .69, 0.))
	drive.panel.queue_redraw()
	if movie:
		await process_frame


func grid():
	await choose("restart")
	drive.update(.0)
	shots.clear()
	check(not drive.started and drive.paused, "Back to grid")
	check(event.sim.control.history.is_empty() and not event.escort.visible, "Flag leaked")
	check(not event.decisions and not event.engineer.line, "Old ruling or engineer")
	check(
		not event.board.player.ruling.outstanding and not event.board.player.ruling.log,
		"Old penalty"
	)


func finish(label: String):
	var sim := event.sim
	check(drive.paused and event.finished and not sim.car.stopped, "Stopped before " + label)
	var old := sim.car.running_time
	for i in 210:
		if sim.finished:
			break
		drive.update(1. / 60.)
		if movie:
			await process_frame
	check(sim.finished and sim.board.classified == 20, "Unclassified cars in " + label)
	check(sim.car.running_time == old, "Player time ran on in " + label)
	check(not viewer.race.api.active and not viewer.race.models, "Opened a replay")
	var row := sim.board.player
	print(
		label,
		" • P",
		row.road_place,
		" → P",
		sim.board.position,
		" • ",
		row.end_ms,
		" ms • ",
		row.ruling.summary(),
		" • ",
		sim.control.history
	)
	await show(label, 2.8)
	key(KEY_TAB)
	check(event.decisions and event.page == 0, "Stewards shortcut")
	await show(label + "-decisions", 3.5)
	await choose("results")
	check(not event.decisions, "Could not return to classification")


func penalty(stop: bool):
	var sim := event.sim
	await choose("distance/3" if stop else "distance/1")
	await choose("braking_help/1")
	if stop:
		key(KEY_P)
		check(sim.pit.requested == 1, "Box on the first lap")
		frame_label("Standard rules · Light braking")
		await show("penalty-plan", 2.5)
	await lights(false)
	var rule := event.board.player.ruling
	var pit := sim.pit
	var premature := false
	for i in 6000:
		var t := sim.time
		var focus := stop and pit.in_lane and pit.index >= 237. and pit.index < 334.
		var live := (t >= 7.5 and t < 16.) or focus
		# Follow Norris into the braking zone and stay on the throttle.
		# The revised field leaves a clear lane on the centre line.
		await step(live, false, -.705 if sim.tick >= 900 and sim.tick < 1500 else 0.)
		if t >= 7.5 and not shots.has("late"):
			frame_label("Contact at Rettifilo")
			shots.late = true
		if t >= 12.5 and not shots.has("decision"):
			check(rule.outstanding == 5 and rule.collisions == 1, "Rear contact penalty")
			check(
				event.engineer.line.contains("+5 s") and sim.control.phase == PHASE.YELLOW,
				"No decision"
			)
			await show("decision")
			shots.decision = true
		if t >= 16. and not shots.has("early"):
			key(KEY_SPACE)
			drive.update(0.)
			await choose("braking_help/2")
			key(KEY_SPACE)
			check(not drive.paused and drive.car.assist.braking == 2, "Restoring Early")
			shots.early = true
		if focus and not shots.has("box"):
			frame_label("Serve five seconds before work begins")
			shots.box = true
		if pit.penalty_left > .001:
			premature = premature or event.crew.lift > 0. or event.tools.playing or pit.visit.fitted
			if pit.penalty_left < 3.5 and not shots.has("waiting"):
				check(
					event.crew.visible and event.crew.red.visible and rule.held == 5, "Penalty hold"
				)
				shots.waiting = true
				await show("crew-waiting")
		elif pit.driver.stopped and event.crew.lift > .055 and not shots.has("tools"):
			check(rule.outstanding == 0 and rule.served == 5, "Service started during penalty")
			shots.tools = true
			await show("tools")
		if drive.paused:
			break
	check(shots.has("decision") and not premature, "No decision or early jack")
	if stop:
		check(
			shots.has("waiting") and shots.has("tools") and sim.player.visits == 1, "Missed service"
		)
		check(rule.served == 5 and not rule.outstanding, "Hold not counted")
		check(event.board.player.end_ms == event.board.player.score_ms, "Counted twice")
	else:
		check(
			event.board.player.score_ms - event.board.player.end_ms == 5000, "No elapsed adjustment"
		)
	frame_label("Served penalty · Classification and stewards")
	await finish("served" if stop else "adjusted")
	await grid()


func virtual():
	var sim := event.sim
	await choose("distance/10")
	await choose("rules/0")
	check(not sim.board.player.ruling.compulsory, "Relaxed requires tyres")
	await choose("rules/2")
	check(sim.board.player.ruling.level == Ruling.Level.STRICT, "Strict button")
	await choose("rules/1")
	await choose("drill/1")
	await choose("plan/4")
	frame_label("Ten laps · Virtual safety car drill")
	await show("vsc-grid", 2.1)
	await lights(false)
	drive.action("rules/0")
	drive.action("drill/0")
	var d := sim.control
	check(sim.rules == Ruling.Level.STANDARD and d.drill == DRILL.VIRTUAL, "Changed rules at speed")
	for i in 1800:
		var t := sim.time
		await step((t >= 18. and t < 25.) or (t >= 53. and t < 59.))
		if t > 21.4 and not shots.has("vsc"):
			check(d.vsc and sim.player.protected and not event.escort.visible, "VSC")
			check(
				event.lights.labels[0].text == "VSC" and event.lights.labels[0].visible, "VSC panel"
			)
			shots.vsc = true
			await show("vsc")
			if not movie:
				key(KEY_H)
				await show("vsc-minimal")
				key(KEY_H)
		if t > 53. and not shots.has("ending"):
			frame_label("VSC ending · Wait for green")
			check(d.phase == PHASE.ENDING and sim.player.protected, "Early green")
			shots.ending = true
			await show("vsc-ending")
		if sim.time >= 59. or drive.paused:
			break
	check(d.phase == PHASE.GREEN and not sim.player.protected, "VSC restriction left on")
	check(shots.size() == 2 and sim.time >= 59., "VSC sequence incomplete")
	key(KEY_SPACE)
	await grid()


func frozen():
	var d := event.sim.control
	var left := d.hold_ticks
	var car: Transform3D = event.models[4].transform
	var clock := event.sim.time
	check(event.lights.screens[0].material_override == event.lights.red, "No red panel")
	check(event.sim.car.speed == 0. and not event.escort.visible, "Red did not stop the player")
	await show("suspended")
	if movie:
		return
	key(KEY_R)
	check(event.board.recoveries == 0 and not drive.paused, "Recovered while suspended")
	key(KEY_SPACE)
	await show("suspended-paused")
	for j in 15:
		drive.update(.125)
	check(d.hold_ticks == left and clock == event.sim.time, "Red countdown continued on pause")
	check(event.models[4].transform == car and not event.engineer.playing, "Pause leaked")
	key(KEY_SPACE)
	check(not drive.paused and d.hold_ticks == left, "Resume")


func suspension():
	var sim := event.sim
	await choose("drill/3")
	await choose("plan/4")
	frame_label("Red flag drill · Medium to Hard on lap four")
	await show("plan", 2.6)
	await lights(false)
	var d := sim.control
	var pit := sim.pit
	var lit := false
	var last := -1
	for i in 16000:
		var t := sim.time
		var service := pit.in_lane and pit.index > 262. and pit.index < 323.
		var final_straight := (
			sim.player.row.laps == 9 and sim.player.station > sim.course.length - 510
		)
		var live := (
			(t >= 15. and t < 30.)
			or (t >= 87. and t < 91.)
			or (t >= 125. and t < 131.)
			or (t >= 153. and t < 166.)
			or service
			or final_straight
		)
		if t >= 87. and not shots.has("detail"):
			shots.detail = true
			frame_label("Safety car · On circuit")
		if t >= 125. and not shots.has("in-lap"):
			shots["in-lap"] = true
			frame_label("Lights out · Safety car in this lap")
		if t >= 153. and not shots.has("restart"):
			shots.restart = true
			frame_label("Rolling restart · Hold position to the line")
		if service and not shots.has("service"):
			frame_label("Lap four · Second dry compound")
			shots.service = true
		if final_straight and not shots.has("flag"):
			frame_label("Chequered flag")
			shots.flag = true
		if (t >= 87. and t < 91.) != drive.clean:
			key(KEY_H)
		await step(live, drive.clean)
		if d.phase != last:
			print(
				"At ",
				sim.time,
				" s • ",
				Director.TITLES[d.phase],
				" • frame ",
				Engine.get_process_frames()
			)
			last = d.phase
		if d.phase == PHASE.YELLOW and t > 16.4 and not shots.has("yellow"):
			shots.yellow = true
			check(sim.player.protected and Messages.active(event), "Missing yellow")
			await show("yellow")
		if d.phase == PHASE.STOPPING and not shots.has("red"):
			shots.red = true
			await show("red")
		if d.suspended and not shots.has("hold"):
			shots.hold = true
			await frozen()
		if d.convoy and d.escort.flash:
			lit = lit or event.escort.glow.visible
			if t >= 87.2 and event.escort.glow.visible and not shots.has("car"):
				shots.car = true
				check(event.escort.visible and event.escort.wheels.size() == 4, "No safety car")
				await show("safety-car")
			if t >= 26. and not shots.has("queue"):
				shots.queue = true
				await show("queue")
		if d.phase == PHASE.IN_LAP and not shots.has("lights"):
			check(not event.escort.glow.visible and event.escort.visible, "Roof still lit")
			shots.lights = true
			await show("in-lap")
		if d.phase == PHASE.RESTART and not shots.has("line"):
			check(sim.player.protected and d.escort.in_lane, "Released before timing stripe")
			shots.line = true
			await show("rolling")
		if (
			d.phase == PHASE.GREEN
			and d.rehearsed
			and not sim.player.protected
			and not shots.has("go")
		):
			shots.go = true
			check(sim.player.release_line == 0. and is_inf(sim.player.race_limit), "Limit survived")
			await show("go")
		if pit.visit and pit.visit.fitted and not shots.has("legal"):
			shots.legal = true
			check(
				not sim.player.row.ruling.need_change and sim.player.compound == "HARD", "Dry rule"
			)
			await show("legal")
		if drive.paused:
			break
	check(lit and d.escort.parked and not d.escort.flash, "Escort never flashed or never cleared")
	check(sim.board.player.ruling.compounds.size() == 2 and sim.board.player.laps == 10, "Tyres")
	check(not sim.board.player.ruling.disqualified and not sim.board.invalid_laps, "Invalid result")
	check(shots.size() == 14, "Missing flag or pit sequence " + str(shots.keys()))
	frame_label("Classification and race control")
	await finish("classified")
	if not movie:
		# Exercise overflow pages independently of the number of incidents
		# a clean run produces. Only the presentation log changes.
		for k in 13:
			sim.board.player.ruling.log.append("L%d   Pagination check" % k)
		key(KEY_TAB)
		await choose("later")
		check(event.page == 1, "Next page")
		await choose("earlier")
		check(event.page == 0, "Previous page")
	await grid()


func no_change():
	var sim := event.sim
	await choose("drill/0")
	await choose("next_set/MEDIUM")
	await choose("plan/4")
	await lights(false)
	var rule := event.board.player.ruling
	for i in 10500:
		await step(false)
		if event.engineer.line.begins_with("Select a different") and not shots.has("same"):
			shots.same = true
			await show("same")
		if event.engineer.line.begins_with("Last chance") and not shots.has("last"):
			shots.last = true
			await show("last")
		if drive.paused:
			break
	check(shots.size() == 2, "Missing compound warnings " + str(shots))
	check(
		sim.player.visits == 1 and rule.disqualified and rule.compounds.size() == 1, "Same compound"
	)
	await finish("excluded")
	check(sim.board.order[-1] == sim.board.player, "DSQ ahead of finisher")
	await grid()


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
	await open_single()
	event = drive.interactive
	check(
		event.sim.rules == Ruling.Level.STANDARD and event.sim.control.drill == DRILL.OFF,
		"Defaults"
	)
	if not movie:
		await penalty(false)
	await penalty(true)
	await virtual()
	await suspension()
	if not movie:
		await no_change()
	print("End frame • ", Engine.get_process_frames() - film_start)
	var escort := event.escort
	var panels := event.lights
	var radio := event.engineer
	await leave()
	check(
		not is_instance_valid(escort) and not is_instance_valid(panels),
		"Race control meshes leaked"
	)
	check(not is_instance_valid(radio), "Race engineer leaked")
	viewer.queue_free()
	await process_frame
	print("Race control session • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))
