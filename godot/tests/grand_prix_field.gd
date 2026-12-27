extends SceneTree
## Fast, full-event regression check. grand_prix.mjs --field supplies the same
## snapshots and coordinate windows as the API, with a stepped service clock.
const Standings = preload("res://drive/standings.gd")
const Opponents = preload("res://drive/opponents.gd")

var viewer
var board: Standings
var field: Opponents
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
		if not board.matches(motion.state, motion.cars) or not field.load_grid():
			return "Wrong grid"
		board.setup(motion.cars, board.full)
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
	if crossings != board.field.size() or max_error > 100.:
		return "Incorrect final lap count or crossing"
	# The timing feed and the road projection update at different instants.
	# A one-place difference near a pass or a pit stop is expected.
	if checked < 40000 or close < .99 * checked or not pit_samples:
		return "Insufficient coverage or inaccurate running order"
	return ""


func sample_frame(compare: bool) -> String:
	var replay = viewer.race
	var drive = viewer.drive
	if replay.motion.time_ms(elapsed) != board.course.start + elapsed:
		return "Missing coordinate coverage"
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
			if last.has(n):
				var offset := absf(float(last[n]) - row.laps * drive.track.length)
				max_error = maxf(max_error, offset)
				crossings += 1
				last.erase(n)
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
