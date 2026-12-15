extends RefCounted
## The challenge is a separate leaderboard. A recording and the player can
## both wear #16, but only one of them belongs in each result.
const SEAT := 16
const DISTANCES := [1, 3, 53]
const FULL := 53
const TARGETS := "res://art/monza/grand_prix.json"


class Entry:
	var number: int
	var code: String
	var color: Color
	var laps: int
	var end_ms: int
	var score_ms: int
	var place := 0
	var retired := false
	var progress := -1.
	var done := false
	var missing := false
	var pit := false

	func _init(id: int, name: String, tint: Color):
		number = id
		code = name
		color = tint


var course: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(TARGETS))
var distance := 1
var field := {}
var player := Entry.new(SEAT, "YOU", Color("ff394b"))
var order: Array[Entry] = []
var recorded: Array[Entry] = []
var position := 0
var chequered_ms := 0
var last_ms := 0
var missing := 0
var interrupted := false
var recoveries := 0
var invalid_laps := 0
var last_recorded_ms := 0


func _init():
	for entry in course.targets.values():
		last_recorded_ms = maxi(last_recorded_ms, int(entry.end))


func matches(state: Dictionary, cars: Dictionary) -> bool:
	if (
		state.get("source") != "history"
		or not state.get("session")
		or state.session.key != course.session
		or state.playback.start != course.start
		or state.playback.end < course.start + last_recorded_ms
		or state.totalLaps != FULL
		or cars.size() != course.targets.size()
	):
		return false
	for n in cars:
		if not course.targets.has(str(n)):
			return false
	return true


func setup(cars: Dictionary, laps: int):
	assert(laps in DISTANCES)
	distance = laps
	chequered_ms = 0
	last_ms = 0
	field.clear()
	recorded.clear()
	order.clear()
	player = Entry.new(SEAT, "YOU", Color("ff394b"))
	order.append(player)
	interrupted = false
	recoveries = 0
	invalid_laps = 0
	for n in cars:
		var car: Dictionary = cars[n]
		var row := Entry.new(n, car.abbreviation, Color(car.color))
		var target: Dictionary = course.targets[str(n)]
		if laps == FULL:
			row.laps = int(target.laps)
			row.end_ms = int(target.end)
			row.retired = target.place == null
			row.place = int(target.place) if not row.retired else cars.size() + 1
			row.score_ms = int(target.score) if target.score != null else row.end_ms
		else:
			row.laps = laps
			row.end_ms = int(target.first if laps == 1 else target.third)
			row.score_ms = row.end_ms
		last_ms = maxi(last_ms, row.end_ms)
		field[n] = row
		recorded.append(row)
		if n != SEAT:
			order.append(row)
			if row.laps == laps and (not chequered_ms or row.score_ms < chequered_ms):
				chequered_ms = row.score_ms
	if laps == FULL:
		recorded.sort_custom(func(a: Entry, b: Entry): return a.place < b.place)
	else:
		recorded.sort_custom(ahead)


static func ahead(a: Entry, b: Entry) -> bool:
	if a.retired != b.retired:
		return not a.retired
	if a.laps != b.laps:
		return a.laps > b.laps
	if a.score_ms != b.score_ms:
		return a.score_ms < b.score_ms
	# A tie at millisecond precision cannot beat an existing time.
	return b.code == "YOU" and a.code != "YOU"


static func running_ahead(a: Entry, b: Entry) -> bool:
	if (a.done and a.retired) != (b.done and b.retired):
		return b.done and b.retired
	# A lapped finisher cannot jump in front of a car still on the lead lap.
	# Apply the historical time penalties only in the results.
	if a.done and b.done and a.laps == b.laps:
		return a.end_ms < b.end_ms
	return a.progress > b.progress


## Unwrap the road position independently of small discrepancies between
## recorded lap times and the model's stripe. The pit has its own survey.
func observe(row: Entry, station: float, length: int, lap_hint: int):
	if row.progress < 0.:
		row.progress = (maxi(1, lap_hint) - 1) * length + station
	else:
		row.progress += wrapf(station - row.progress, -length * .5, length * .5)
	row.missing = false


func rank(progress: float):
	if player.done:
		return
	player.progress = progress
	missing = 0
	for row in order:
		if row.missing:
			missing += 1
	order.sort_custom(running_ahead)
	position = order.find(player) + 1 if not missing else 0


func crossing(laps: int, time_ms: int, valid: bool) -> bool:
	if not valid:
		invalid_laps += 1
	# A lapped player takes the next flag in the full GP. The short
	# challenges compare exactly one or three laps from the standing start.
	if laps < distance and (distance != FULL or time_ms < chequered_ms):
		return false
	player.laps = laps
	player.score_ms = time_ms
	player.done = true
	order.sort_custom(ahead)
	position = order.find(player) + 1
	return true
