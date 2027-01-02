extends SceneTree
## Full client integration using the local test server and real historical stream.
var viewer
var drive
var gp
var replay
var api
var failures := 0
var pilot = load(get_script().resource_path.get_base_dir().path_join("pilot.gd"))
var capture_dir := OS.get_environment("F1_GP_CAPTURE")
var images := {}
var laps := maxi(1, int(OS.get_environment("F1_GP_LAPS")))
var push := OS.get_environment("F1_GP_PUSH") == "1"
var guided := OS.get_environment("F1_GP_GUIDED") == "1"
var stops := 0
var was_in_pit := false
var retired := false

# Ferrari's recorded grid position, starters and recorded grid markings at lights out.
# Includes pit starters and excludes withdrawals and non-starters.
const SEASON := {
	9472: [2, 20, 20],
	9480: [2, 20, 20],
	9488: [4, 19, 17],
	9496: [8, 18, 0],
	9673: [6, 20, 19],
	9515: [3, 20, 18],
	9531: [11, 20, 18],
	9539: [5, 20, 19],
	9550: [6, 20, 19],
	9558: [11, 19, 18],
	9566: [6, 20, 19],
	9574: [1, 20, 20],
	9582: [6, 20, 19],
	9617: [4, 20, 19],
	9625: [4, 20, 19],
	9636: [6, 18, 17],
	9655: [5, 20, 20],
	9662: [19, 20, 20],
}


func _initialize():
	run.call_deferred()


func check(ok: bool, reason: String):
	if not ok:
		push_error(reason)
		failures += 1


func capture(label: String):
	if not capture_dir:
		return
	await RenderingServer.frame_post_draw
	# Encoding PNGs on the main thread during playback can stall the test
	# physics while the real server continues to run.
	images[label] = root.get_texture().get_image()


func choose(key: String):
	if not capture_dir:
		drive.action(key)
		return
	await RenderingServer.frame_post_draw
	if not drive.panel.buttons.has(key):
		push_error("Missing race button " + key)
		quit(1)
		await process_frame
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.position = drive.panel.get_viewport_transform() * drive.panel.buttons[key].get_center()
	click.pressed = true
	Input.parse_input_event(click)
	Input.flush_buffered_events()
	click = click.duplicate()
	click.pressed = false
	Input.parse_input_event(click)
	Input.flush_buffered_events()


func prepare():
	var until := Time.get_ticks_msec() + 110000
	while not gp.ready and not gp.feed.error and Time.get_ticks_msec() < until:
		drive.update(1. / 60.)
		await process_frame
	if not gp.ready:
		push_error("Could not prepare the grid: %s / %s" % [gp.feed.error, gp.feed.status])
		quit(1)
		await process_frame


func check_pause():
	var elapsed: float = drive.car.running_time
	var first: Transform3D = replay.models[81].transform
	var old_epoch: String = api.motion.state.motionEpoch
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	await prepare()
	await create_timer(.35).timeout
	drive.update(.125)
	check(drive.paused and drive.car.running_time == elapsed, "Player advanced while paused")
	check(first == replay.models[81].transform, "Opponents advanced while paused")
	var p: Dictionary = api.motion.state.playback
	check(not p.playing and p.time == gp.feed.origin + roundi(elapsed * 1000.), "Wrong paused time")
	check(api.motion.state.motionEpoch != old_epoch, "Pause did not stop the original epoch")
	await capture("paused")
	drive.action("pause")
	check(drive.paused, "Resumed without focus")
	drive._notification(Node.NOTIFICATION_APPLICATION_FOCUS_IN)
	drive.action("pause")
	check(not drive.paused, "Did not resume in neutral")
	print("Pause/play at %.3f s • both clocks held" % elapsed)


func grid_views():
	var grid: Transform3D = drive.model.transform
	var rival_number := 55 if replay.models.has(55) else 38
	var following: Transform3D = replay.models[rival_number].transform
	drive.action("views")
	drive.action("onboard")
	await capture("grid-views")
	if capture_dir:
		var mirror = drive.views.mirror
		check(mirror.find_world_3d() == root.find_world_3d(), "Isolated mirror world")
		var inside := 0
		for n in replay.models:
			var rival = replay.models[n]
			if rival.visible and mirror.eye.is_position_in_frustum(rival.position):
				inside += 1
		check(
			inside >= mini(8, gp.board.order.size() - gp.board.position - 1),
			"Missing recorded cars behind the player"
		)
		print("Grid mirror • ", inside, " recorded cars behind")
	drive.action("mirror/2")
	await capture("grid-split")
	var look := InputEventKey.new()
	look.keycode = KEY_Q
	look.pressed = true
	drive.handle(look)
	check(drive.camera.basis.z.dot(grid.basis.x) > .99, "Rear grid camera")
	await capture("grid-rear")
	look.pressed = false
	drive.handle(look)
	drive.action("mark/2")
	check(drive.model.transform != grid and drive.car.pose() == grid, "Preview moved the player")
	drive.action("chase")
	drive.action("mirror/1")
	drive.action("views")
	check(drive.paused and drive.model.transform == grid, "Grid preview did not restore player")
	check(
		(
			replay.models[rival_number].transform == following
			and not api.motion.state.playback.playing
		),
		"Viewfinder advanced the recording"
	)


func monitor_race():
	var row = gp.board.field[81]
	var bay: int = replay.projections[replay.models[81]].station - drive.track.length
	var service: bool = row.pit and bay >= 246 and bay <= 488
	if service and not was_in_pit:
		stops += 1
		print("PIA into the pits at %.3f s" % drive.car.running_time)
	was_in_pit = service
	if not retired and gp.board.field[22].done:
		retired = true
		check(not replay.models[22].visible, "Retired car on circuit")
		check(absf(drive.car.running_time - 637.092) < .13, "Retired at the wrong time")
		print("TSU retired after seven complete laps")


func run():
	if not OS.get_environment("F1_API_URL").begins_with("http://127.0.0.1:"):
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	drive = viewer.drive
	drive.controls.select(-1)
	drive.action("start/solo")
	var monaco: bool = drive.track.id == 9523
	var singapore: bool = drive.track.id == 9606
	var vegas: bool = drive.track.id == 9644
	var baku: bool = drive.track.id == 9598
	var miami: bool = drive.track.id == 9507
	var pole: int = {9523: 1, 9598: 1, 9606: 9, 9507: 2}.get(drive.track.id, 4)
	var season: Array = SEASON.get(drive.track.id, [])
	if season:
		pole = season[0]
	if (drive.track.surface.street or season) and not push:
		guided = true
	if not guided:
		drive.action("steering_help/0")
		drive.action("braking_help/0")
	if push:
		check(not guided, "Choose one driver")
		drive.controls.pressure = 0
		drive.action("power_return/2")
	replay = viewer.race
	api = replay.api
	check(not api.active, "Entered the network from solo mode")
	await process_frame
	await capture("solo")
	await choose("gp")
	gp = drive.gp
	await prepare()
	await choose("distance/%d" % laps)
	check(gp.board.distance == laps, "Wrong race distance")
	drive.panel.queue_redraw()
	check(
		(
			gp.opponents.visible_count
			== (season[1] - 1 if season else (15 if monaco else (18 if vegas else 19)))
		),
		"Incomplete grid"
	)
	check(gp.board.position == pole and gp.board.order[pole - 1].code == "YOU", "Wrong position")
	if season:
		check(gp.board.order.size() == season[1], "Recorded grid size")
		check(drive.track.on_grid(gp.opponents.station), "Grid outside reviewed range")
		check(gp.feed.origin == gp.board.course.start, "Wrong session clock")
		for n in gp.board.withdrawn:
			check(not replay.models.has(int(n)), "Withdrawn driver on grid")
		for n in gp.board.field:
			var row = gp.board.field[n]
			if row.pit_launch:
				check(row.pit and replay.models[n].visible, "Missing launch in lane #%d" % n)
		check(replay.starting_grid.count == season[2], "Painted an unrecorded grid box")
	elif monaco:
		check(gp.board.full == 76 and gp.feed.origin == 1716731224470, "Wrong restart")
		check(not replay.models.has(31) and not replay.models.has(11), "Missing cars resurrected")
		check(gp.board.recorded.size() == (20 if laps == 76 else 16), "Results")
		check(absf(drive.car.station - 3242.) < 1., "Wrong pole position")
		check(drive.car.lap.opening, "Waiting for opening stripe")
	else:
		check(
			replay.starting_grid.count == (18 if baku else (19 if vegas else 20)),
			"Missing session-specific grid"
		)
		if singapore:
			check(gp.board.full == 62 and gp.feed.origin == 1727006637136, "Wrong race")
			check(absf(drive.car.station - 4858.) < 1., "Wrong P9 position")
			check(drive.car.lap.opening, "P9 must cross the stripe before lap one")
		elif miami:
			check(gp.board.full == 57 and gp.feed.origin == 1714939403795, "Miami clock")
			check(absf(drive.car.station - 80.) < 1. and not drive.car.lap.opening, "Miami P2")
			check(gp.board.order[0].number == 1 and gp.board.order[2].number == 55, "Front rows")
		elif baku:
			check(gp.board.full == 51 and gp.feed.origin == 1726398250844, "Wrong Baku start")
			check(absf(drive.car.station - 65.) < 1. and not drive.car.lap.opening, "Pole")
			for n in [44, 31]:
				var row = gp.board.field[n]
				check(
					row.queued and row.pit and replay.models[n].visible, "Missing starter #%d" % n
				)
				check(gp.board.order[18 if n == 44 else 19] == row, "Wrong order in lane")
		elif vegas:
			check(gp.board.full == 50 and gp.feed.origin == 1732428220010, "Wrong race")
			check(absf(drive.car.station - 41.) < 1., "Wrong P4 position")
			check(not drive.car.lap.opening, "Ferrari already beyond the stripe")
			check(gp.board.order[-1].number == 43 and gp.board.field[43].queued, "Lost pit start")
			check(not replay.models[43].visible and not gp.board.interrupted, "Premature pit fix")
		else:
			check(245 < drive.car.station and drive.car.station < 246, "Wrong grid station")
	check(not replay.models[16].visible and drive.model.visible, "Two Ferraris in the player slot")
	if miami:
		var fix: Vector3 = drive.track.road.world(Vector2(2779, -464))
		var offset: float = drive.track.direction(80).cross(
			drive.car.position - Vector2(fix.x, fix.z)
		)
		check(absf(offset - 2.75) < .001, "Miami P2 side")
	elif baku:
		# Offsets apply to the recorded start fix, which lies 115 mm
		# to the right of the surveyed lap underneath the grid.
		var fix: Vector3 = drive.track.road.world(Vector2(1865, -258))
		var offset: float = drive.track.direction(65).cross(
			drive.car.position - Vector2(fix.x, fix.z)
		)
		check(absf(offset - 2.75) < .001, "Baku pole side")
	elif not season:
		check(absf(drive.car.lateral - (-2.75 if vegas else 2.75)) < .1, "Wrong side of the grid")
	check(
		api.motion.state.playback.speed == 1 and not api.motion.state.playback.playing, "Grid clock"
	)
	await capture("grid")
	await grid_views()
	print(
		"Standing grid • ",
		gp.board.position,
		" / ",
		gp.board.order.size(),
		" • ",
		gp.opponents.visible_count,
		" opponents"
	)
	await choose("pause")
	check(gp.opponents.fades[63] == 0., "Grid camera obscured P3")
	check(gp.signals.lit == 0, "Lights were already on")
	for i in 325:
		drive.advance(1. / 60., Vector3(0, 1, 0), false)
		drive.panel.queue_redraw()
		if i == 275:
			check(gp.signals.lit == 5, "Start bridge was dark")
			await capture("lights")
	check(drive.car.running_time == 0. and drive.car.speed == 0., "Jumped the lights")
	var previous := Time.get_ticks_usec()
	var worst := 0.
	var snap := [0.2, 2., 5., 9., 11., 14., 18., 30., 48., 75., 90.]
	var ghost := false
	var cockpit := false
	var paused_once := false
	var lap := 1
	var limit := Time.get_ticks_msec() + (11700000 if laps == gp.board.full else 510000)
	while not drive.paused and Time.get_ticks_msec() < limit:
		await process_frame
		var now := Time.get_ticks_usec()
		var delta := (now - previous) * .000001
		previous = now
		if delta > .125:
			print("Slow frame • %.3fs at %.3fs" % [delta, drive.car.running_time])
		if api.loaded and gp.feed.phase == gp.feed.Phase.PLAYING:
			var lead: float = (
				api.motion.time_ms(Time.get_ticks_msec())
				- gp.feed.origin
				- drive.car.running_time * 1000.
			)
			if lead > worst + 150 or api.motion.buffering:
				print(
					"Server ahead • %.1f ms at %.3fs, buffering " % [lead, drive.car.running_time],
					api.motion.buffering
				)
				worst = lead
		var input: Vector3 = Vector3(0, 1, 0) if guided else pilot.command(drive.car, push)
		drive.controls.lever_demand = input.y
		drive.advance(minf(delta, .125), input, false)
		if drive.car.running_time > 4. and not ghost:
			check(gp.signals.lit == 0, "Red lights remained on after the start")
			ghost = true
			drive.action("reference")
		if drive.car.running_time > 9.5 and not cockpit:
			cockpit = true
			check(replay.models[16].visible and gp.opponents.dots.has(16), "Missing optional ghost")
			check(gp.board.field[16] not in gp.board.order, "Ghost received a second score")
			drive.action("camera")
		if drive.car.running_time > 24. and drive.onboard:
			drive.action("camera")
		if drive.car.running_time > 25. and not paused_once:
			paused_once = true
			await check_pause()
			previous = Time.get_ticks_usec()
		if laps == 53 and drive.track.id == 9590:
			monitor_race()
		if lap != drive.car.lap.number:
			print("Lap ", lap, " • ", drive.car.lap.last_time, " s • P", gp.board.position)
			lap = drive.car.lap.number
		drive.panel.queue_redraw()
		viewer.scenery.present(drive.car.running_time)
		if snap and drive.car.running_time >= snap[0]:
			print(
				"T ",
				snap[0],
				" • P",
				gp.board.position,
				"  station ",
				int(drive.car.station),
				"  visible ",
				gp.opponents.visible_count
			)
			await capture("race-%04d" % roundi(10. * snap.pop_front()))
	print("Finish • ", drive.car.running_time, " • ", drive.reason, " • P", gp.board.position)
	check(gp.finished and drive.car.lap.last_valid, "Did not complete the race")
	check(not gp.board.interrupted and not gp.board.invalid_laps, "Missing samples or invalid laps")
	if laps == 53 and drive.track.id == 9590:
		check(retired and stops == 2, "Retirement or McLaren pit cycles missing")
	if push:
		check(gp.board.player.laps == laps and gp.board.position == 1, "Wrong lead finish")
		check(not gp.board.field[81].done, "Missed the flag while the field was still running")
	elif season and laps == gp.board.full:
		check(
			(
				gp.board.player.laps == laps
				or (
					gp.board.player.laps < laps
					and gp.board.player.score_ms >= gp.board.chequered_ms
				)
			),
			"Wrong flag"
		)
		check(
			gp.board.recorded.size() == season[1] + gp.board.withdrawn.size(),
			"Lost original classification"
		)
	elif laps == 76:
		check(gp.board.player.laps < 76 and gp.board.position == 16, "Wrong lapped finish")
		check(
			gp.board.recorded[0].laps == 78 and gp.board.recorded[0].score_ms == 8595554,
			"Original result"
		)
	elif laps == 50:
		check(gp.board.player.laps < laps and gp.board.position == 18, "Wrong lapped finish")
		check(gp.board.recorded[0].score_ms == 4925969, "Winner")
		check(gp.board.recorded[3].score_ms == 4940252, "Ferrari result")
		check(gp.board.recorded[13].number == 43, "Pit starter result")
		check(gp.board.recorded[18].laps == 25 and gp.board.recorded[19].laps == 15, "Retirements")
	elif laps == 51:
		check(gp.board.player.laps < 51 and gp.board.position == 19, "Baku lapped finish")
		check(gp.board.recorded[0].score_ms == 5578007, "Piastri time")
		check(gp.board.recorded[1].score_ms == 5588917, "Leclerc time")
		check(
			gp.board.recorded[8].number == 44 and gp.board.recorded[14].number == 31, "Pit results"
		)
		check(gp.board.recorded[16].laps == 49 and gp.board.recorded[17].laps == 49, "Lap 50")
	elif laps == 57:
		check(gp.board.player.laps < 57 and gp.board.position == 19, "Miami lapped finish")
		check(gp.board.recorded[0].score_ms == 5449876, "Norris result")
		check(gp.board.recorded[2].score_ms == 5459796, "Leclerc result")
		check(gp.board.recorded[19].laps == 27 and gp.board.field[2].retired, "Sargeant DNF")
	elif laps == 62:
		check(gp.board.player.laps < laps and gp.board.position == 19, "Wrong lapped finish")
		check(
			gp.board.recorded[0].laps == 62 and gp.board.recorded[0].score_ms == 6052571, "Winner"
		)
		check(gp.board.recorded[4].score_ms == 6115001, "Ferrari result")
		check(gp.board.recorded[18].laps == 57 and gp.board.recorded[19].laps == 15, "Retirements")
	elif laps == 53 and drive.track.id == 9590:
		var expected := 45 if guided else 46
		check(gp.board.player.laps == expected and gp.board.position == 19, "Wrong lapped finish")
	else:
		check(gp.board.player.laps == laps, "Incorrect challenge distance")
	check(
		gp.board.position > 0 and gp.board.order[gp.board.position - 1] == gp.board.player,
		"Results"
	)
	check(not api.active, "Private view still active after the race")
	await capture("result")
	await choose("recorded")
	check(gp.show_recorded and gp.board.player not in gp.board.recorded, "Historical results")
	await capture("historical")
	await choose("personal")
	check(not gp.show_recorded, "Results did not switch back")
	await choose("restart")
	await prepare()
	check(not gp.finished and drive.paused and not drive.started, "Restart skipped setup")
	check(drive.car.running_time == 0. and gp.board.position == pole, "Grid not restored")
	var lights = gp.signals
	await choose("solo")
	check(not is_instance_valid(lights), "Left the lights on track")
	check(not drive.sound.rivals, "Kept opponent engine sounds in practice")
	check(not drive.gp and not api.active and not replay.models, "Practice inherited the field")
	check(
		drive.car.lap.number == 0 and replay.starting_grid.count == 0, "Left GP paint in practice"
	)
	await choose("tour")
	# A long frame while switching to Solo can consume a timer before
	# HTTPRequest even sends the DELETE. Wait for the actual completion.
	if api.changing_view:
		await api.view_settled
	check(not api.active and not viewer.drive and not replay.models, "Leaked state")
	viewer.queue_free()
	await process_frame
	for label in images:
		var filename := capture_dir.path_join(str(label) + ".png")
		check(images[label].save_png(filename) == OK, "Could not save " + str(label))
	print(gp.board.title, " GP checks finished, failures = ", failures)
	quit(int(failures > 0))
