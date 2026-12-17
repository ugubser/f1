extends RefCounted
## Offline rolling starts on dry Monza. These windows use the same
## survey stations for practice and analysis of completed flying laps.
const Trace = preload("res://drive/lap_trace.gd")
const COUNTDOWN := 3.
const SECTIONS := [
	{"name": "Rettifilo", "turns": "T1–2", "start": 410, "finish": 1020, "kmh": 300, "turn": 0},
	{"name": "Biassono", "turns": "T3", "start": 1020, "finish": 1540, "kmh": 145, "turn": 2},
	{"name": "Roggia", "turns": "T4–5", "start": 1590, "finish": 2230, "kmh": 285, "turn": 3},
	{"name": "Lesmo 1", "turns": "T6", "start": 2230, "finish": 2590, "kmh": 165, "turn": 5},
	{"name": "Lesmo 2", "turns": "T7", "start": 2590, "finish": 2980, "kmh": 155, "turn": 6},
	{"name": "Ascari", "turns": "T8–10", "start": 3370, "finish": 4280, "kmh": 285, "turn": 7},
	{"name": "Alboreto", "turns": "T11", "start": 4580, "finish": 5450, "kmh": 285, "turn": 10}
]

var index: int
var section: Dictionary
var countdown := COUNTDOWN
var finished := false
var reason := ""
var time_ms := 0
var entry_kmh := -1
var lowest_kmh := 0
var exit_kmh := -1
var first_brake := INF
var automatic := false
var crossings := PackedInt32Array()
var gap_ms := INF
var previous := {}
var previous_ms: int:
	get:
		return previous.get("time_ms", 0)
var improved := false
var records: Dictionary
var key := ""


func _init(which: int, session_records: Dictionary):
	index = which
	section = SECTIONS[index]
	records = session_records


func reset(car):
	countdown = COUNTDOWN
	finished = false
	reason = ""
	time_ms = 0
	entry_kmh = -1
	lowest_kmh = section.kmh
	exit_kmh = -1
	first_brake = INF
	automatic = false
	crossings = PackedInt32Array()
	crossings.resize(section.finish - section.start + 1)
	gap_ms = INF
	improved = false
	previous = {}
	key = ""
	car.rolling_start(section.start, section.kmh)
	car.lap.valid = true


static func record_key(which: int, controls) -> String:
	return (
		"%d-%d-%d-%d"
		% [which, controls.steering_help, controls.braking_help, controls.power_return]
	)


func configure(controls):
	var group := record_key(index, controls)
	if key and group != key:
		reason = "Driving aids changed"
		return
	key = group
	previous = records.get(key, {})


func waiting(delta: float) -> bool:
	if countdown <= 0.:
		return false
	countdown = maxf(0., countdown - clampf(delta, 0., .125))
	return true


func includes_turn(turn: Array) -> bool:
	return turn[0] >= section.start and turn[0] < section.finish


## One elapsed time per metre, even if the car stops for a long time.
## A second pass over the same marker cannot improve its split.
func record_crossings(before: float, station: float, elapsed: float, step: float):
	var start: int = section.start
	var last := mini(floori(station), section.finish)
	for gate in range(maxi(floori(before), start) + 1, last + 1):
		var i := gate - start
		if crossings[i]:
			continue
		var fraction := inverse_lerp(before, station, gate)
		crossings[i] = roundi((elapsed - step * (1. - fraction)) * 1000.)
		if previous_ms and not reason and previous.crossings[i]:
			gap_ms = crossings[i] - previous.crossings[i]


## Called once per physics tick. Score the instant the front-to-back
## centre of the car crosses the exit, independent of the display rate.
func observe(car, before: float, step: float) -> bool:
	var marker: float = car.track.TURNS[section.turn][0]
	if not is_finite(first_brake) and (car.manual_brake or car.assist.brake_request > .03):
		first_brake = marker - before
		automatic = not car.manual_brake
	if before < marker and car.station >= marker:
		entry_kmh = roundi(car.speed * 3.6)
	lowest_kmh = mini(lowest_kmh, roundi(car.speed * 3.6))
	if not reason:
		if car.crashed or car.impact_time > 0.:
			reason = "Barrier contact"
		elif car.wrong_way:
			reason = "Wrong way"
		elif car.outside or car.stopped:
			reason = "Track limits"
		elif not car.lap.valid:
			reason = "Missed gate"
	if car.stopped or car.wrong_way:
		finished = true
		return true
	record_crossings(before, car.station, car.running_time, step)
	if car.station < section.finish:
		return false
	time_ms = crossings[-1]
	exit_kmh = roundi(car.speed * 3.6)
	finished = true
	improved = reason.is_empty() and (not previous_ms or time_ms < previous_ms)
	if improved and key:
		records[key] = {
			"time_ms": time_ms,
			"first_brake": first_brake,
			"automatic": automatic,
			"crossings": crossings,
			"speeds": [entry_kmh, lowest_kmh, exit_kmh]
		}
	return true


static func section_at(station: float) -> int:
	# A miss on a long approach belongs to the next braking zone.
	for i in SECTIONS.size():
		if station <= SECTIONS[i].finish:
			return i
	return 0


static func segment_ms(trace: Trace, section: Dictionary, max_gap_ms: float) -> int:
	var start := trace.time_at(section.start, max_gap_ms)
	var finish := trace.time_at(section.finish, max_gap_ms)
	return roundi(finish - start) if start >= 0. and finish > start else 0


static func compare(lap: Trace, reference: Trace, max_gap_ms: float) -> Array[Vector2i]:
	var rows: Array[Vector2i] = []
	for section in SECTIONS:
		var current := segment_ms(lap, section, INF)
		var other := segment_ms(reference, section, max_gap_ms)
		rows.append(Vector2i(current, other))
	return rows


static func biggest_loss(rows: Array[Vector2i]) -> int:
	var which := 0
	var largest := 0
	for i in rows.size():
		var split := rows[i]
		if split.y > 0 and split.x - split.y > largest:
			largest = split.x - split.y
			which = i
	return which
