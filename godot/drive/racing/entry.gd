extends RefCounted
## One local game entrant. A row can be shared with the timing tower, but
## neither a simulated car nor a result is ever inserted in replay.motion.
enum Move { LINE, GRID, PASS, DEFEND, YIELD, PIT }
const Standings = preload("res://drive/standings.gd")
const Track = preload("res://drive/track.gd")
const Car = preload("res://drive/car.gd")
const Stint = preload("res://drive/racing/stint.gd")
const Ruling = preload("res://drive/racing/ruling.gd")
const CarSpec = preload("res://drive/racing/performance.gd")
const RUN_OUT := 700.


class Result:
	extends Standings.Entry
	var ruling := Ruling.new()
	var road_place := 0
	var last_crossing_ms := 0
	var cuts_at_line := 0
	var best_ms := 0
	var best_lap := 0
	var best_at_ms := 0

	func record_lap(lap: int, ms: int, valid: bool):
		var elapsed := ms - last_crossing_ms
		if valid and lap == laps + 1 and ruling.cuts == cuts_at_line and elapsed > 0:
			if best_ms == 0 or elapsed < best_ms:
				best_ms = elapsed
				best_lap = lap
				best_at_ms = ms
		last_crossing_ms = ms
		cuts_at_line = ruling.cuts


var row: Result
var spec: Dictionary
var number: int
var human: bool
var sprint := false
var lap_length: int
var on_track: bool:
	get:
		# Keep the actual cars in a photo finish. Their times are locked
		# at the stripe, but they drive on until clear of the pit exit.
		return not row.done or (not human and row.progress < row.laps * lap_length + RUN_OUT)
var stint: Stint
var compound: String:
	get:
		return stint.compound
var plan: Array = []
var position := Vector2.ZERO
var axis := Vector2.RIGHT
var tangent := Vector2.RIGHT
var station := 0.
var lane := 0.
var speed := 0.
var side_speed := 0.
var previous := 0.
var travel := 0.
var yaw := 0.
var bend := 0.
var target := 0.
var requested := 0.
var limit := 100.
var race_limit := INF
var protected := false
var release_line := 0.
var guard_number := 0
var delta_at := INF
var delta := 0.
var pace := 1.
var wake := 0.
var tune: CarSpec
var launch := 0.
var move := Move.GRID
var commit_until := 0.
var defend_after := 0.
var touching_until := 0.
var player_touch_until := 0.
var stop_index := 0
var pit_start := INF
var entry_blocked := false
var box := 0.
var service_until := 0.
var held := false
var pit_y := 0.
var offset := 0.
var entry_lane := 0.
var side_push := 0.
var visits := 0
var stopped := false
var line_bias := 0.
var released_at := 0.


func _init(
	source: Dictionary, track: Track, start: Transform3D, index: int, laps: int, local: bool
):
	spec = source
	number = int(spec.number)
	human = local
	sprint = track.roster.sprint_laps > 0
	lap_length = track.length
	row = Result.new(number, "YOU" if human else spec.code, Color(spec.color))
	stint = Stint.new(lap_length, laps, spec.compound, track.full_laps)
	# A lap-one service (Stroll at Baku) must not leak into the short
	# practice races. A wet strategy can still call its own tyre changes.
	if not sprint and not human and laps >= Stint.SHORT:
		plan = sprint_plan() if laps == Stint.SHORT else spec.strategy
	position = Track.flat(start.origin)
	axis = Track.flat(start.basis.x).normalized()
	launch = .14 + .013 * (number % 11) + .006 * spec.slot
	commit_until = 3.3 + .07 * spec.slot
	line_bias = ((number * 7) % 9 - 4) * .105
	if index >= lap_length:
		assert(spec.box.has("pitIndex"))
		row.pit_launch = spec.box
		row.queued = true
		row.pit = true
		move = Move.PIT
		launch = spec.box.releaseMs * .001
		pit_start = track.pit_in - lap_length
		var metres := track.pit_path.distance_at(index - lap_length)
		row.progress = pit_start + track.pit_path.progress(metres)
		station = fposmod(row.progress, lap_length)
		tangent = axis
		pit_y = start.origin.y
	else:
		station = track.project(position, index)
		tangent = track.direction(int(station))
		row.progress = track.grid_progress(station)
	lane = track.direction(int(station)).cross(position - track.point(station))
	target = lane
	previous = row.progress


func configure_car(track: Track, mode: int):
	tune = CarSpec.new(track.id, spec.chassis, mode)
	# The pre-G62 median already contains both car and driver effects.
	# Never multiply it into the new chassis or equal-performance field.
	if mode == CarSpec.Mode.LEGACY:
		pace = track.pace_ms / spec.median
	else:
		pace = 1. if human else 1. + CarSpec.driver_gain(number)


func set_rules(level: int, laps: int, grid: Array):
	row.ruling.configure(level, laps, compound, sprint)
	if human or not spec.strategy.is_empty():
		return
	# #22 retired before a service was recorded. A simulated finisher
	# needs a legal strategy. Use his team bay and a game-only visit.
	plan = []
	if row.ruling.compulsory:
		for mate in grid:
			if mate.chassis == spec.chassis and not mate.strategy.is_empty():
				var lap := 6 if laps == Stint.SHORT else 30
				plan = [
					{
						"lap": lap,
						"bay": mate.strategy[0].bay,
						"stationary": 2800,
						"compound": "MEDIUM" if compound == "HARD" else "HARD"
					}
				]
				break


func fit(rubber: String):
	stint.fit(rubber)
	row.ruling.use(rubber)


func sprint_plan() -> Array:
	# Ten laps compress tyre use but never the clock, lane speed or
	# service time. Vary the stop window by each driver's first stint.
	if spec.strategy.is_empty():
		return []
	var original: Dictionary = spec.strategy[0]
	var hard := compound == "HARD"
	var window := clampi(roundi(original.lap / stint.wear_rate), 3, 5)
	if hard:
		window = clampi(roundi(original.lap / stint.wear_rate), 6, 7)
	var first := sprint_visit(original, window, "MEDIUM" if hard else "HARD")
	if not hard and spec.strategy.size() > 1 and original.lap <= 16:
		return [first, sprint_visit(spec.strategy[1], 8, "SOFT")]
	return [first]


static func sprint_visit(visit: Dictionary, lap: int, rubber: String) -> Dictionary:
	# Exclude unusually long stationary periods from this game format.
	return {
		"bay": visit.bay,
		"lap": lap,
		"stationary": clampi(visit.stationary, 2200, 3400),
		"compound": rubber
	}


func read_player(car: Car):
	previous = row.progress
	position = car.position
	axis = Vector2.from_angle(car.heading)
	tangent = car.track.direction(int(car.station))
	station = car.station
	lane = car.lateral
	speed = car.speed if not car.wrong_way else -car.speed
	side_speed = tangent.cross(axis) * car.speed
	row.progress = (car.lap.number - 1) * car.track.length + station
	# At a backward stripe crossing, the lap counter has not advanced.
	if not car.lap.next and station > car.track.length * .5:
		row.progress -= car.track.length


func braking(v2: float) -> float:
	return (15.8 + .0028 * v2) * stint.grip * tune.braking


func accelerate(dt: float, power: float):
	var v2 := speed * speed
	var push := minf(12.5 + .0021 * v2, 842. / maxf(speed, 1.)) * power * tune.power
	var drag := .00090 * v2 * tune.aero(wake)
	var drive := push - .34 - drag
	var decel := braking(v2)
	if (
		protected
		and guard_number != 0
		and speed >= race_limit + Car.FULL_LIMIT_BRAKE
		and tune.mode != CarSpec.Mode.LEGACY
	):
		# When braking hard for a queue, use the available tyre force
		# plus air resistance, just as the player's car does.
		decel += drag
	var goal := minf(race_limit, minf(limit, requested))
	if stint.water > 0. or stint.treaded:
		drive = minf(drive, Stint.Tyres.traction(v2) * stint.grip * tune.braking) - stint.drag
	var change := clampf(goal - speed, -decel * dt, maxf(.3, drive) * dt)
	speed = maxf(0., speed + change)


func steer(dt: float):
	# A lane change is a continuous manoeuvre. Side velocity is bounded by
	# travel speed, including immediately after a stop or during a squeeze.
	var side_limit := minf(4.85, speed * .23)
	var demand := clampf((target - lane) * 2.95, -side_limit, side_limit)
	side_speed = move_toward(side_speed, demand, 12. * dt)
	side_speed = clampf(side_speed, -side_limit, side_limit)
	lane += side_speed * dt


func pose(track: Track) -> Transform3D:
	if not row.pit:
		return track.pose(position, axis, station)
	var forward := Vector3(axis.x, 0., axis.y)
	return Transform3D(
		Basis(forward, Vector3.UP, forward.cross(Vector3.UP)),
		Vector3(position.x, pit_y + .032, position.y)
	)
