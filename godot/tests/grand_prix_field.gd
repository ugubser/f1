extends SceneTree
## Fast, full-event regression check. grand_prix.mjs --field supplies the same
## snapshots and coordinate windows as the API, with a stepped service clock.
const Standings = preload("res://drive/standings.gd")
const Opponents = preload("res://drive/opponents.gd")

const Car = preload("res://drive/car.gd")
# Whole seconds bracketing the recorded merge. The last clean pit fix
# and first road fix differ by a few hundred ms on the shared tarmac.
const PIT_EXIT := {
	9488: [13, 15],  # Melbourne
	9673: [13, 15],  # Shanghai
	9515: [18, 20],  # Imola
	9531: [21, 25],  # Montréal, two cars
	9539: [16, 18],  # Barcelona
	9550: [20, 22],  # Spielberg
	9558: [19, 21],  # Silverstone
	9566: [14, 17],  # Hungaroring
	9582: [21, 23],  # Zandvoort
	9598: [16, 21],  # Baku, two cars
	9617: [12, 14],  # Austin
	9625: [13, 16],  # Mexico
	9636: [31, 34],  # Interlagos
	9644: [18, 20],  # Las Vegas
}
var viewer
var board: Standings
var field: Opponents
var driver: Car
var elapsed := 0
var duration := 0
var frames := 0
var poses := 0
var held := 0
var pit_samples := 0
var checked := 0
var exact := 0
var close := 0
var last := {}
var crossings := 0
var max_error := 0.


func _initialize():
	run.call_deferred()


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	board = Standings.new(viewer.drive.track)
	field = Opponents.new(viewer.race, viewer.drive.track, board)
	var failure := inspect_field()
	field.clear()
	viewer.queue_free()
	await process_frame
	if failure:
		push_error("Field at %d ms • %s" % [elapsed, failure])
		quit(1)
		return
	print(
		"Frames %d • car poses %d • held %d • pit samples %d" % [frames, poses, held, pit_samples]
	)
	print("Recorded positions %d • exact %d • within one %d" % [checked, exact, close])
	print("Final crossings %d • largest offset %.1f m" % [crossings, max_error])
	quit()


func accept_window(window: Variant) -> String:
	var motion = viewer.race.motion
	if not window or window.state.playback.time != board.course.start + elapsed:
		return "Missing or mistimed snapshot"
	if not motion.snapshot(window.state, elapsed):
		return "Invalid snapshot"
	if window.packet and not motion.coordinates(window.packet, elapsed):
		return "Invalid coordinates"
	if elapsed == 0:
		if board.course.session == 9507:
			if motion.state.totalLaps != 57:
				return "Post-flag timing pulse counted as a lap"
			var old: Dictionary = motion.state.duplicate()
			old.totalLaps = 58
			if not board.matches(old, motion.cars):
				return "The prior API recording should work"
			old.totalLaps = 56
			if board.matches(old, motion.cars):
				return "Accepted a different race distance"
		if not board.matches(motion.state, motion.cars) or not field.load_grid():
			return "Wrong grid"
		board.setup(motion.cars, board.full)
		driver = viewer.drive.car
		driver.assist.steering = 2
		driver.assist.braking = 2
		driver.grid_start(field.grid, field.station)
		duration = int(motion.state.playback.end - board.course.start)
	if window.until <= elapsed or window.until > duration:
		return "Invalid window"
	return ""


func inspect_field() -> String:
	while true:
		var window = JSON.parse_string(OS.read_string_from_stdin(1048576))
		var failure := accept_window(window)
		if failure:
			return failure
		var first := true
		while elapsed < window.until:
			var error := sample_frame(first)
			if error:
				return error
			first = false
			elapsed = mini(elapsed + 100, duration)
		if elapsed == duration:
			break
	var error := sample_frame(false)
	if error:
		return error
	var completed := board.field.values().filter(func(row): return row.laps > 0)
	if crossings != completed.size() or max_error > 100.:
		return "Incorrect final lap count or crossing (%d, %.1f m)" % [crossings, max_error]
	# The timing feed and the road projection update at different instants.
	# A one-place difference near a pass or a pit stop is expected.
	if checked < 40000 or close < .99 * checked or not pit_samples:
		return "Insufficient coverage or inaccurate running order (%d/%d)" % [close, checked]
	return check_finish()


func check_finish() -> String:
	# A lapped driver might still need part of a lap after the final
	# recorded sample. Continue only the player's own local physics.
	for i in 1800:
		if board.player.done:
			break
		advance_player(.1)
	if not board.player.done or board.invalid_laps or board.interrupted:
		return "No clean player finish"
	# At Interlagos, the player can cover all 69 laps before a
	# recorded field delayed by the red flag. Only the challenge
	# continues driving while the recording is stationary.
	if board.course.session == 9636:
		if board.player.laps != 69 or board.player.score_ms >= board.chequered_ms:
			return "Wrong finish ahead of the red-flagged field"
	elif not board.player.laps < board.full or board.player.score_ms < board.chequered_ms:
		return (
			"Wrong lapped finish %d/%d %d vs %d"
			% [board.player.laps, board.full, board.player.score_ms, board.chequered_ms]
		)
	print(
		(
			"Guided driver • %d laps • P%d • %d ms"
			% [board.player.laps, board.position, board.player.score_ms]
		)
	)
	return check_results()


func baku_results() -> String:
	if board.position != 19 or board.player.laps != 42:
		return "Wrong 51-lap challenge result"
	if board.recorded[0].score_ms != 5578007 or board.recorded[1].score_ms != 5588917:
		return "Changed Azerbaijan results"
	if board.recorded[8].number != 44 or board.recorded[14].number != 31:
		return "Missing Baku pit starters"
	if board.field[31].laps != 50 or board.field[77].laps != 50:
		return "Wrong Baku lap deficit"
	if not board.field[22].retired or board.field[11].retired or board.field[55].retired:
		return "Classified retirements or unclassified driver"
	return ""


func check_results() -> String:
	if board.course.session == 9507:
		if board.position != 19 or not board.field[2].retired or board.field[2].laps != 27:
			return "Incorrect Miami retirement or player finish"
		if board.recorded[0].score_ms != 5449876 or board.recorded[2].score_ms != 5459796:
			return "Changed Miami results"
		if board.recorded[18].number != 20 or board.recorded[18].score_ms != 5534559:
			return "Lost post-race time adjustment"
		return ""
	if board.course.session == 9598:
		return baku_results()
	if board.course.session == 9644:
		return vegas_results()
	if board.course.session == 9606:
		if board.position != 19 or not board.field[23].retired or board.field[20].retired:
			return "Incorrect Singapore classification"
		if board.recorded[0].score_ms != 6052571 or board.recorded[4].score_ms != 6115001:
			return "Changed historical results"
	return ""


func vegas_results() -> String:
	if board.position != 18 or not board.field[23].retired or not board.field[10].retired:
		return "Incorrect Vegas classification"
	if board.recorded[0].score_ms != 4925969 or board.recorded[3].score_ms != 4940252:
		return "Changed Vegas results"
	if board.recorded[13].number != 43 or board.recorded[16].laps != 49:
		return "Pit starter or lapped finisher missing"
	return ""


func advance_player(dt: float):
	var before := driver.lap.number
	driver.advance(dt, Vector3.UP)
	if before != driver.lap.number:
		var finish := roundi(1000. * (driver.running_time - driver.lap.elapsed))
		board.crossing(before, finish, driver.lap.last_valid)


func sample_frame(compare: bool) -> String:
	var replay = viewer.race
	var drive = viewer.drive
	if replay.motion.time_ms(elapsed) != board.course.start + elapsed:
		return "Missing coordinate coverage"
	# The test service advances in 100 ms intervals. Feed the driver's
	# normal 120 Hz physics up to each inspection, then sample the
	# recording at the exact service instant, even after the player's flag.
	if not board.player.done:
		advance_player(elapsed * .001 - driver.running_time)
		if driver.stopped:
			return "Stopped on track"
	drive.car.running_time = elapsed * .001
	field.draw_field(drive.car, drive.camera)
	frames += 1
	# Include the hidden #16 in the comparison to the original field.
	var rows := board.field.values()
	if compare:
		rows.sort_custom(Standings.running_ahead)
	var rank := 0
	for row in rows:
		rank += 1
		var n: int = row.number
		if row.done:
			# A first-lap retirement has no finish-line crossing to measure.
			if last.has(n) and row.laps > 0:
				var offset := absf(float(last[n]) - row.laps * drive.track.length)
				max_error = maxf(max_error, offset)
				crossings += 1
				last.erase(n)
			continue
		if row.pit_launch:
			var failure := check_pit_launch(row)
			if failure:
				return failure
			if elapsed < row.pit_launch.firstFixMs:
				continue
		if row.missing:
			return "Missing pose for " + row.code
		poses += 1
		last[n] = row.progress
		if replay.projections[replay.models[n]].held:
			held += 1
		if row.pit:
			pit_samples += 1
		if compare:
			var recorded: Dictionary = replay.motion.cars[n]
			var lap := maxi(1, int(recorded.lap) - board.skipped) if recorded.lap else 1
			var station: float = row.progress - (lap - 1) * drive.track.length
			if station < -300 or station > drive.track.length + 300:
				return "Lost a lap for " + row.code
			if recorded.position != null:
				checked += 1
				exact += int(rank == recorded.position)
				close += int(absf(rank - recorded.position) <= 1.)
	return ""


func check_pit_launch(row: Standings.Entry) -> String:
	if row.queued != (elapsed < row.pit_launch.releaseMs):
		return "Incorrect pit release"
	if elapsed < row.pit_launch.firstFixMs:
		var car: MeshInstance3D = viewer.race.models[row.number]
		if car.visible or is_finite(row.progress) or not row.pit:
			return "Showing the old Sands fix before car 43 reaches the pit lane"
	else:
		var bounds: Array = PIT_EXIT[int(board.course.session)]
		if elapsed < 1000 * bounds[0] and not row.pit:
			return "Pit start came from main road " + row.code
		if elapsed >= 1000 * bounds[1] and elapsed < 40000 and row.pit:
			return "Pit starter never joined the road " + row.code
	return ""
