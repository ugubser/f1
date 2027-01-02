extends SceneTree
## Real viewer frame loop, physical keyboard events, HTTP commands and socket
## recovery. Run only with the disposable loopback server in grand_prix.mjs.
const Track = preload("res://drive/track.gd")
const Racer = preload("res://drive/racing/entry.gd")
const Contact = preload("res://drive/racing/contact.gd")
const GP = preload("grand_prix.gd")
const Field = preload("res://replay/field.gd")
# Test fixtures from the recorded event. Local standing boxes, remaining
# GP distance, last recorded car, starting tyre of #16 and a stationary
# service sample [driver, seconds since start, measured pit station].
const WEEKENDS := {
	9472: [20, 57, 18, "SOFT", [4, 1290.478, 451]],  # Bahrain
	9480: [20, 50, 23, "MEDIUM", [44, 3587.545, 365]],  # Jeddah
	9488: [18, 58, 27, "MEDIUM", [81, 761.331, 405]],  # Melbourne
	9496: [20, 51, 2, "MEDIUM", [18, 3211.164, 423]],  # Suzuka
	9515: [19, 63, 18, "MEDIUM", [22, 1009.802, 486]],  # Imola
	9531: [18, 70, 24, "INTERMEDIATE", [4, 2387.393, 347]],  # Montreal
	9539: [19, 66, 27, "SOFT", [10, 3125.254, 486]],  # Barcelona
	9550: [19, 71, 31, "MEDIUM", [3, 737.037, 540]],  # Spielberg
	9558: [19, 52, 20, "MEDIUM", [55, 4807.862, 694]],  # Silverstone
	9566: [19, 70, 14, "MEDIUM", [31, 541.541, 634]],  # Hungaroring
	9574: [20, 44, 27, "MEDIUM", [4, 3197.278, 372]],  # Spa
	9582: [19, 72, 20, "MEDIUM", [14, 2419.095, 349]],  # Zandvoort
	9617: [19, 56, 10, "MEDIUM", [4, 3254.824, 478]],  # Austin
	9625: [19, 71, 11, "MEDIUM", [44, 2597.397, 330]],  # Mexico
	9636: [19, 69, 24, "INTERMEDIATE", [14, 2337.271, 502]],  # Interlagos
	9655: [20, 57, 30, "MEDIUM", [4, 3208.233, 787]],  # Lusail
	9662: [20, 58, 81, "MEDIUM", [30, 2143.653, 527]],  # AbuDhabi
	9673: [19, 56, 2, "MEDIUM", [1, 2416.321, 449]],  # Shanghai
}
var season: Array
var meeting: Array
var viewer
var drive
var gp
var replay
var api
var checks := 0
var failures := 0
var monaco := false
var singapore := false
var vegas := false
var baku := false
var grid_count := 20
var original_session: int
var slot := 4


func _initialize():
	run.call_deferred()


func check(ok: bool, description: String):
	checks += 1
	if not ok:
		push_error(description)
		failures += 1


func until(condition: Callable, why: String, timeout := 10000):
	var expires := Time.get_ticks_msec() + timeout
	while not condition.call():
		if Time.get_ticks_msec() > expires:
			push_error("Timeout: %s, API %s / %s" % [why, api.status, api.error])
			quit(1)
			await process_frame
			return
		await process_frame


func key(code: Key, down: bool, shift := false):
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.keycode = code
	event.pressed = down
	event.shift_pressed = shift
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func press(code: Key, shift := false):
	key(code, true, shift)
	key(code, false, shift)


func ready():
	return drive.paused and gp.ready


func test_loading(origin: String):
	# No request may leave this computer. Invalid origin fails locally.
	OS.set_environment("F1_API_URL", "http://insecure.invalid")
	drive.action("gp")
	gp = drive.gp
	await until(func(): return not gp.feed.error.is_empty(), "local refusal")
	OS.set_environment("F1_API_URL", origin)
	check(drive.paused and not drive.started and not gp.grid_loaded, "Invented a starting grid")
	check(not api.view_path and not replay.models, "Opened a view for an invalid API")
	press(KEY_ENTER)
	drive.action("distance/3")
	await until(ready, "retry and load circuit", 140000)
	check(gp.board.distance == 3 and gp.board.position == slot, "Selection lost during loading")
	check(not gp.board.interrupted, "A fresh run inherited a connection issue")
	var compound: Color = (
		Color(Field.RUBBER[meeting[3]]) if meeting else (Color.WHITE if monaco else drive.MEDIUM)
	)
	check(drive.rubber == compound, "Starting tyre sidewall")
	print("API rejection, manual retry and grid load passed")


func test_countdown():
	key(KEY_W, true)
	await process_frame
	press(KEY_ENTER)
	check(drive.paused and not drive.started, "Started without neutral")
	key(KEY_W, false)
	await process_frame
	press(KEY_ENTER)
	await until(func(): return gp.signals.lit == 2, "two illuminated columns")
	check(gp.opponents.fades[81] == 0., "Piastri missing on the starting grid")
	# At some meetings Piastri starts outside the 60 m audio radius.
	var voices: Array = gp.opponents.nearby.keys()
	check(not voices.is_empty(), "No nearby engine on the grid")
	var sound_car: int = voices.front() if meeting and voices else 81
	check(drive.sound.motor.playing and drive.sound.rivals[sound_car].playing, "Silent grid")
	check(drive.sound.rivals.size() < 19 and not drive.sound.rivals.has(16), "Extra engine")
	press(KEY_SPACE)
	var red: float = gp.countdown
	await until(ready, "paused countdown")
	await create_timer(.2).timeout
	check(red > 0. and red < gp.LIGHTS and red == gp.countdown, "Countdown drift")
	check(gp.signals.lit == 2 and gp.signals.get_child(1).visible, "Lost the paused lights")
	check(not gp.signals.get_child(2).visible, "A column lit too early")
	check(not api.motion.state.playback.playing, "Recording rolled before lights out")
	check(
		not drive.sound.motor.playing and not drive.sound.rivals[sound_car].playing,
		"Noise on pause"
	)
	press(KEY_SPACE)
	key(KEY_W, true)
	await create_timer(.1).timeout
	check(drive.car.speed == 0. and drive.car.running_time == 0., "Accelerated on red")
	await until(func(): return drive.car.running_time > 1.5, "first metres", 18000)
	check(gp.signals.lit == 0, "Red at launch")
	check(drive.car.speed > 12., "No keyboard drive")
	check(
		(
			gp.opponents.visible_count == (season[1] - 1 if season else (15 if monaco else 19))
			and not gp.board.missing
		),
		"Lost a starter"
	)
	check(replay.models[81].visible and not replay.models[16].visible, "Incorrect field")
	press(KEY_L)
	await until(func(): return replay.models[16].visible, "reference on")
	check(gp.board.field[16] not in gp.board.order, "Extra scored car")
	check(not drive.sound.rivals.has(16), "Reference should be silent")
	if meeting and gp.opponents.nearby:
		sound_car = gp.opponents.nearby.keys().front()
	check(
		drive.sound.rivals[sound_car].position == replay.models[sound_car].position,
		"Opponent audio lag"
	)
	press(KEY_M)
	check(not drive.sound.rivals[sound_car].playing and not drive.sound.motor.playing, "Mute grid")
	press(KEY_M)
	await until(func(): return drive.sound.rivals[sound_car].playing, "unmute field")
	press(KEY_L)
	await until(func(): return not replay.models[16].visible, "reference off")
	press(KEY_C)
	check(drive.onboard, "No onboard camera")
	print("Keyboard, countdown, cameras and optional ghost passed")


func check_pose():
	var at: float = gp.feed.origin + drive.car.running_time * 1000.
	var sample: Dictionary = api.motion.sample(81, at)
	var pose: Transform3D = drive.track.road.sample_pose(
		sample, replay.projections[replay.models[81]]
	)
	check(pose.is_equal_approx(replay.models[81].transform), "Competitor off the physics tick")


func test_interruptions():
	check_pose()
	var old_id: String = api.view_path
	var generation: int = api.generation
	api.socket.close()
	await until(func(): return drive.paused and generation != api.generation, "socket loss")
	var held: float = drive.car.running_time
	var opponents: Transform3D = replay.models[81].transform
	await until(ready, "replace stream after disconnect", 30000)
	check(gp.board.interrupted and drive.started, "Disconnect was not marked")
	check(api.view_path == old_id, "Reconnection created a second view")
	check(held == drive.car.running_time and drive.car.throttle == 0., "Player ran during outage")
	check(replay.models[81].transform == opponents, "Field moved during outage")
	check(
		absf(api.motion.state.playback.time - gp.feed.origin - held * 1000.) <= .51, "Resume drift"
	)
	press(KEY_ENTER)
	check(drive.paused, "Held throttle bypassed neutral after reconnect")
	key(KEY_W, false)
	await process_frame
	press(KEY_ENTER)
	await until(func(): return drive.car.running_time > held + .15, "post-disconnect resume")
	check_pose()
	print("Closed WebSocket, held both cars and rejoined at %.3f s" % held)
	for command in [
		{"action": "seek", "time": gp.feed.origin + 180000.}, {"action": "speed", "speed": 10}
	]:
		# Force an unexpected change from outside the driving UI.
		api.command(command)
		await until(ready, "reject " + command.action)
		var p: Dictionary = api.motion.state.playback
		check(drive.car.running_time < held + 5., "Unexpected time jump during " + command.action)
		check(not p.playing and p.speed == 1, "Wrong speed after " + command.action)
		check(absf(p.time - gp.feed.origin - drive.car.running_time * 1000.) <= .51, "Seek drift")
		var frozen: float = drive.car.running_time
		press(KEY_ENTER)
		await until(func(): return drive.car.running_time > frozen + .12, "resuming recording")
		check_pose()
	print("Rejected externally changed time and speed")


## Stop reading the open socket until the prefetched data runs out. When
## reads resume, queued frames from the old epoch must not move either car.
func test_exhausted_window():
	var view: String = api.view_path
	var covered: float = (api.motion.coverage - gp.feed.origin) * .001
	var before: float = drive.car.running_time
	api.set_process(false)
	await until(func(): return drive.paused, "exhausted coordinate window")
	var held: float = drive.car.running_time
	var other: Transform3D = replay.models[81].transform
	check(held > before and held <= covered, "Did not respect buffered time")
	check(not drive.reason.is_empty(), "Buffer pause lacks an explanation")
	api.set_process(true)
	await until(ready, "window after stalled socket", 30000)
	check(api.view_path == view, "Opening a fresh stream changed views")
	check(held == drive.car.running_time and other == replay.models[81].transform, "Stale frame")
	var at: float = api.motion.state.playback.time - gp.feed.origin
	check(absf(at - held * 1000.) <= .51, "Wrong tick after refilling the window")
	press(KEY_ENTER)
	await until(func(): return drive.car.running_time > held + .12, "resume after refill")
	check_pose()
	print("Paused at the end of buffered data and rejoined at %.3f s" % held)


func test_recovery():
	var before: float = drive.car.running_time
	var point: int = drive.track.recovery(drive.car.station)
	var opening: bool = drive.car.lap.opening
	# Some grids are entirely behind the stripe. Until the car crosses
	# it, the approach is a valid place to resume the standing lap.
	if point == drive.track.approach and not opening:
		point = 0
	press(KEY_R)
	await until(ready, "recovery")
	check(drive.car.running_time == before and drive.car.speed == 0., "Recovery reset time")
	check(gp.board.recoveries == 1 and not drive.car.lap.valid, "Recovery scored")
	check(drive.car.station == point, "Wrong recovery checkpoint")
	check(
		drive.car.lap.number == 1 and drive.car.lap.opening == opening,
		"Recovery crossed the timing line"
	)
	press(KEY_R, true)
	await until(ready, "restart")
	check(drive.car.running_time == 0. and gp.countdown == gp.LIGHTS, "Grid reset")
	check(gp.board.position == slot and not drive.started, "Player not back in starting position")
	check(not gp.board.interrupted and not gp.board.recoveries, "Carried old lap state")
	check(gp.board.distance == 3 and not api.motion.state.playback.playing, "Lost distance")
	drive.action("distance/%d" % gp.board.full)
	check(
		(
			gp.board.distance
			== (
				meeting[1]
				if meeting
				else {9507: 57, 9523: 76, 9590: 53, 9598: 51, 9606: 62, 9644: 50}[drive.track.id]
			)
		),
		"Cannot select full distance"
	)
	print("Track recovery, restart and distance selection passed")


## Test-only checkpoints exercise the end of a long session in the short
## suite too. Seek the real view. No point, tyre or result is injected.
func checkpoint(seconds: float):
	drive.car.running_time = seconds
	gp.hold(drive.car)
	await until(ready, "checkpoint %.3f" % seconds)
	for row in gp.board.field.values():
		row.progress = -INF
	gp.opponents.draw_field(drive.car, drive.camera)
	check(not gp.board.missing, "Missing recording at %.3f" % seconds)
	check(api.motion.state.playback.time == gp.feed.origin + roundi(seconds * 1000.), "Rejoin")


func _monza_stops():
	await checkpoint(636.)
	check(replay.models[22].visible and not gp.board.field[22].done, "Premature retirement")
	await checkpoint(637.2)
	check(not replay.models[22].visible and gp.board.field[22].done, "Missing retirement")
	await checkpoint(1350.)
	var progress: float = gp.board.field[16].progress
	check(progress > drive.track.length * 14 and not replay.models[16].visible, "Reference lap")
	press(KEY_L)
	check(replay.models[16].visible and gp.board.field[16].progress == progress, "Ghost jump")
	press(KEY_L)
	check(
		not gp.board.field[81].pit and api.motion.cars[81].tire.compound == "MEDIUM", "First stint"
	)
	for time in [1370., 3233.]:
		await checkpoint(time)
		var car = replay.models[81]
		var bay: int = replay.projections[car].station - drive.track.length
		check(car.visible and gp.board.field[81].pit and bay in [341, 342], "McLaren service bay")
		check(api.motion.cars[81].tire.compound == "HARD", "McLaren pit compound")
		check_pose()
		await checkpoint(time + 35.)
		check(not gp.board.field[81].pit, "Car stayed in pit lane")
	print("Retirement, two McLaren services and both exits passed")


func _monaco_stops():
	# Observed stationary fixes on the post-flag race clock. These are
	# independent of the team locations assigned in the offline game.
	await check_stops(
		[
			[77, 1088., 273],
			[18, 3253., 201],
			[18, 3757., 203],
			[44, 3915., 147],
			[1, 3989., 127],
			[2, 4493., 237],
			[24, 5536., 274]
		]
	)


func _singapore_stops():
	# Show the player's optional recording too, including Ferrari's own service.
	press(KEY_L)
	await check_stops(
		[
			[3, 1031.8, 444],
			[23, 1126.33, 419],
			[55, 1315.093, 322],
			[44, 1691.386, 298],
			[14, 2501.937, 370],
			[18, 2632.836, 370],
			[63, 2678.187, 298],
			[11, 2801.057, 273],
			[20, 2835.817, 490],
			[1, 2863.528, 273],
			[27, 2908.727, 490],
			[43, 2906.327, 419],
			[31, 2924.667, 394],
			[4, 2943.887, 339],
			[22, 3319.647, 445],
			[77, 3349.567, 466],
			[24, 3447.897, 466],
			[16, 3587.047, 322],
			[10, 3747.767, 394],
			[81, 3761.587, 346],
			[3, 4643.858, 445],
			[20, 5001.868, 482],
			[3, 5844.089, 445]
		]
	)
	press(KEY_L)
	await checkpoint(1560.)
	check(replay.models[23].visible and not gp.board.field[23].done, "Early retirement")
	await checkpoint(1562.)
	check(not replay.models[23].visible and gp.board.field[23].done, "Williams retirement")


func _vegas_stops():
	# Colapinto's pre-start sample is on the other side of the city.
	# Only a measured pit fix may make the pit starter visible.
	await checkpoint(.7)
	var col = gp.board.field[43]
	check(col.queued and not replay.models[43].visible, "Invented pit starter")
	for t in [1.1, 11.8]:
		await checkpoint(t)
		check(col.queued and col.pit and replay.models[43].visible, "Lost Colapinto in lane")
		check(gp.board.order.back() == col, "Pit starter led before release")
	await checkpoint(13.2)
	check(not col.queued and col.pit, "Pit start release")
	await checkpoint(22.)
	check(not col.pit and col.progress > 416., "First pit exit")
	# Ocon passes through the working lane on lap 11 without a service.
	await checkpoint(1121.)
	check(gp.board.field[31].pit and api.motion.cars[31].tire.compound == "MEDIUM", "Ocon transit")
	await checkpoint(1136.)
	check(not gp.board.field[31].pit, "Ocon transit exit")
	press(KEY_L)
	await check_stops(
		[
			[14, 427.202, 361],
			[16, 913.981, 319],
			[4, 916.341, 335],
			[23, 930.181, 403],
			[18, 936.331, 362],
			[55, 1010.801, 319],
			[10, 1021.901, 383],
			[22, 1023.861, 425],
			[81, 1024.022, 340],
			[1, 1107.481, 261],
			[24, 1130.720, 447],
			[30, 1131.691, 425],
			[63, 1198.741, 292],
			[31, 1240.071, 383],
			[44, 1312.901, 292],
			[27, 1432.120, 467],
			[43, 1643.181, 403],
			[11, 1727.581, 272],
			[20, 1748.051, 467],
			[77, 1750.201, 447],
			[14, 2441.081, 361],
			[81, 2528.561, 339],
			[43, 2648.251, 403],
			[1, 2697.662, 267],
			[44, 2703.031, 293],
			[55, 2804.061, 317],
			[18, 2847.910, 361],
			[22, 2928.512, 420],
			[4, 3011.221, 338],
			[16, 3095.811, 318],
			[63, 3175.352, 291],
			[11, 3225.642, 271],
			[27, 3326.201, 468],
			[24, 3440.602, 447],
			[77, 3564.971, 446],
			[30, 3842.991, 426],
			[31, 4532.591, 383],
			[4, 4769.411, 338]
		]
	)
	press(KEY_L)
	for n in [10, 23]:
		var end: float = gp.board.field[n].end_ms * .001
		await checkpoint(end - .75)
		check(replay.models[n].visible and not gp.board.field[n].done, "Early retirement #%d" % n)
		await checkpoint(end + .25)
		check(not replay.models[n].visible and gp.board.field[n].done, "Retirement #%d" % n)


func _baku_stops():
	for t in [.0, 10.8, 11.3, 22.]:
		await checkpoint(t)
		for n in [44, 31]:
			var row = gp.board.field[n]
			check(replay.models[n].visible and row.queued == (t < 10.9), "Lane release #%d" % n)
			check(row.pit == (t < 22.), "Lane exit #%d" % n)
			if t < 10.9:
				var j: int = replay.projections[replay.models[n]].station - drive.track.length
				check(j == (582 if n == 44 else 575), "Moved a waiting car")
		check(gp.board.field[44].progress > gp.board.field[31].progress, "Reversed queue")
	press(KEY_L)
	await check_stops(
		[
			[18, 141.020, 440],
			[43, 1122.190, 485],
			[14, 1227.991, 437],
			[77, 1265.521, 527],
			[1, 1326.251, 352],
			[63, 1331.531, 369],
			[44, 1351.331, 376],
			[22, 1377.731, 507],
			[11, 1427.841, 346],
			[50, 1575.511, 555],
			[81, 1647.861, 415],
			[27, 1683.781, 553],
			[16, 1751.261, 389],
			[55, 1869.680, 390],
			[18, 2477.591, 436],
			[23, 3416.351, 481],
			[24, 3796.531, 530],
			[4, 4059.661, 413],
			[1, 5348.611, 352],
			[3, 5416.471, 506],
			[31, 5444.251, 463],
			[10, 5541.221, 457]
		]
	)
	press(KEY_L)
	for n in [22, 18, 11, 55]:
		var end: float = gp.board.field[n].end_ms * .001
		await checkpoint(end - .75)
		check(replay.models[n].visible and not gp.board.field[n].done, "Early exit #%d" % n)
		await checkpoint(end + .25)
		check(not replay.models[n].visible and gp.board.field[n].done, "Late exit #%d" % n)


func _miami_stops():
	press(KEY_L)
	# From the stationary fixes, including the unchanged set on #20's final visit.
	await check_stops(
		[
			[23, 967.889, 411],
			[18, 1057.779, 366],
			[2, 1064.219, 411],
			[77, 1069.149, 456],
			[10, 1153.359, 389],
			[27, 1156.189, 477],
			[11, 1602.300, 279],
			[16, 1783.299, 322],
			[31, 2098.939, 390],
			[14, 2101.179, 366],
			[20, 2113.519, 477],
			[1, 2162.759, 278],
			[63, 2285.686, 301],
			[44, 2469.676, 300],
			[81, 2539.796, 345],
			[55, 2541.586, 323],
			[11, 2665.726, 278],
			[22, 2676.406, 434],
			[24, 2695.106, 455],
			[3, 2698.366, 434],
			[18, 2705.316, 366],
			[27, 2707.626, 478],
			[20, 2746.286, 478],
			[4, 2764.186, 345],
			[77, 2848.177, 455],
			[20, 3094.506, 478],
			[81, 3927.256, 345],
			[23, 5154.917, 412],
		]
	)
	press(KEY_L)
	await checkpoint(2584.1)
	check(gp.board.field[2].done and not replay.models[2].visible, "Sargeant retirement")


func check_stops(marks: Array):
	for mark in marks:
		var n: int = mark[0]
		await checkpoint(mark[1])
		var car: MeshInstance3D = replay.models[n]
		var bay: int = replay.projections[car].station - drive.track.length
		check(
			car.visible and gp.board.field[n].pit and absi(bay - mark[2]) <= 1,
			"Service #%d at %d" % [n, bay]
		)
		check_pose()
		await checkpoint(mark[1] + 32.)
		check(not gp.board.field[n].pit, "Stuck on the apron after service")
	print("All %d recorded stops and exits passed" % marks.size())


func test_recording():
	if monaco:
		await _monaco_stops()
	elif singapore:
		await _singapore_stops()
	elif vegas:
		await _vegas_stops()
	elif baku:
		await _baku_stops()
	elif drive.track.id == 9507:
		await _miami_stops()
	elif meeting:
		await check_stops([meeting[4]])
	else:
		await _monza_stops()
	# Only 649 ms separated the last two finishers at Zandvoort.
	await checkpoint(gp.board.last_ms * .001 - .45)
	var last_car: int = (
		meeting[2]
		if meeting
		else {9507: 23, 9523: 10, 9590: 43, 9598: 24, 9606: 55, 9644: 30}[drive.track.id]
	)
	check(gp.opponents.visible_count == 1 and replay.models[last_car].visible, "Last recorded car")
	drive.started = true
	gp.countdown = 0.
	press(KEY_ENTER)
	await until(func(): return not api.active and not gp.opponents.visible_count, "last sample")
	check(not drive.paused and not gp.finished, "Forced the player to stop mid-lap")
	var last: float = drive.car.running_time
	await until(func(): return drive.car.running_time > last + .15, "drive after the recording")
	press(KEY_SPACE)
	await until(ready, "pause beyond final sample")
	check(not api.active, "Reconnected after all cars finished")
	drive.action("restart")
	await until(ready, "return to grid after recording", 30000)
	check(api.loaded and gp.board.position == slot and not drive.started, "Failed to reload grid")
	print("Final sample, independent finish and full restart passed")


func test_interaction():
	# Reproduce a clipped pass against the same car at the same coordinates.
	# The recording is a real paused sample. Only the local test driver moves.
	await checkpoint(7.5)
	var car = drive.car
	var recorded: Transform3D = replay.models[81].transform
	var point := Track.flat(recorded.origin)
	var axis := Track.flat(recorded.basis.x).normalized()
	var station: int = replay.projections[replay.models[81]].station
	var rear := point - axis * 5.42
	car.position = rear
	car.heading = axis.angle()
	car.station = drive.track.project(rear, station - 5.)
	car.speed = 63.
	drive.present()
	gp.opponents.draw_field(car, drive.camera)
	check(gp.opponents.fades[81] > 0., "Recorded overlap did not fade")
	check(recorded == replay.models[81].transform and car.speed == 63., "Contact in recording")
	check_pose()
	drive.action("interactive")
	var game = drive.interactive
	check(not api.active and not drive.gp and not replay.models, "Recorded cars entered game")
	check(not replay.starting_grid.count and game.paint.count == grid_count, "Mixed grids")
	var sim = game.sim
	var other: Racer
	for rival in sim.rivals:
		if rival.number == 81:
			other = rival
			break
	check(other != null, "Missing Piastri")
	car.position = rear
	car.station = drive.track.project(rear, station - 5.)
	car.heading = axis.angle()
	car.speed = 63.
	sim.player.read_player(car)
	other.position = point
	other.axis = axis
	other.station = drive.track.project(point, station)
	other.row.progress = other.station
	other.tangent = drive.track.direction(station)
	other.lane = other.tangent.cross(point - drive.track.point(other.station))
	other.speed = 56.
	var pair: Array[Racer] = [sim.player, other]
	sim.contact.solve(pair, car, 7.5)
	check(sim.contact.count == 1 and car.speed < 63., "No contact in Interactive")
	check(
		Contact.overlap(sim.player, other).z < .002 and other.position != point,
		"Game failed to separate the cars"
	)
	var old = game.models[81]
	drive.action("gp")
	gp = drive.gp
	await until(ready, "return to recorded grid", 30000)
	check(not is_instance_valid(old) and not drive.interactive, "Simulated car leaked")
	check(
		(
			gp.board.position == slot
			and (
				replay.starting_grid.count
				== (season[2] if season else (0 if monaco else grid_count))
			)
		),
		"Did not restore recorded grid"
	)
	check_pose()
	print("Same close pass • #81 kept its recording, then took contact in Interactive")


func test_leave():
	var player = drive.model
	drive.action("race")
	await until(
		func():
			return (
				replay.native and replay.shown >= (season[1] if season else (16 if monaco else 20))
			),
		"switch to replay",
		30000
	)
	check(not viewer.drive and not is_instance_valid(player), "Player leaked into replay")
	check(
		replay.models[16].visible and replay.motion.cars[16].position == slot,
		"Corrupt recorded seat"
	)
	check(not api.motion.state.playback.playing, "Normal replay inherited a running clock")
	press(KEY_F3)
	await process_frame
	drive = viewer.drive
	check(drive and not drive.gp and not api.active, "Drive inherited a replay")
	check(drive.track.id == original_session, "Replay to Drive changed venue")
	drive.action("gp")
	drive.action("solo")
	await create_timer(.3).timeout
	check(not api.active and not replay.models and not replay.starting_grid.count, "Cancelled view")
	press(KEY_ESCAPE)
	await process_frame
	check(not viewer.drive and viewer.hud.visible and not api.active, "Tour did not resume")


func run():
	var origin := OS.get_environment("F1_API_URL")
	if not origin.begins_with("http://127.0.0.1:"):
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	drive = viewer.drive
	drive.action("start/solo")
	monaco = drive.track.id == 9523
	singapore = drive.track.id == 9606
	vegas = drive.track.id == 9644
	baku = drive.track.id == 9598
	grid_count = 18 if baku else (19 if vegas else 20)
	original_session = drive.track.id
	slot = {9523: 1, 9598: 1, 9606: 9, 9507: 2}.get(drive.track.id, 4)
	season = GP.SEASON.get(original_session, [])
	meeting = WEEKENDS.get(original_session, [])
	if meeting:
		slot = season[0]
		grid_count = meeting[0]
	drive.controls.select(-1)
	replay = viewer.race
	api = replay.api
	await process_frame
	await test_loading(origin)
	await test_countdown()
	await test_interruptions()
	await test_exhausted_window()
	await test_recovery()
	await test_recording()
	await test_interaction()
	await test_leave()
	viewer.queue_free()
	await create_timer(.25).timeout
	print("GP transitions • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))
