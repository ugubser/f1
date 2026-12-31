extends RefCounted
## One local season. Only a fully classified race may advance the calendar.
## Save facts about each crossing and recalculate points on load.
const Calendar = preload("res://drive/campaign/calendar.gd")
const Standings = preload("res://drive/campaign/standings.gd")
const Race = preload("res://drive/racing/race.gd")
const Ruling = preload("res://drive/racing/ruling.gd")
const Course = preload("res://drive/racing/course.gd")
const DISTANCES := [1, 3, 10, 0]
const MIXED := 5
const MIX := [0, 0, 1, 0, 2, 0]
const FIELDS := ["number", "laps", "road", "time", "added", "served", "best", "lap", "at", "stops"]
var calendar: Calendar
var slot := 0
var revision := 0
var player := 16
var distance := 2
var pace := 0
var rules := Ruling.Level.STANDARD
var weather := 0
var results := []
var table: Standings
var next: int:
	get:
		return results.size()
var finished: bool:
	get:
		return next == Calendar.SESSIONS.size()
var info: Dictionary:
	get:
		return calendar.drivers[player]


func _init(schedule: Calendar, position: int):
	calendar = schedule
	slot = position


func laps(index: int) -> int:
	return DISTANCES[distance] if DISTANCES[distance] else calendar.events[index].full_laps


func sky(index: int) -> int:
	return MIX[index] if weather == MIXED else weather


func options() -> Dictionary:
	return {
		"player": player, "distance": distance, "pace": pace, "rules": rules, "weather": weather
	}


func result(sim: Race, index: int) -> Dictionary:
	if finished or index != next or not sim.finished or sim.cars.size() != Standings.FIELD:
		return {}
	if sim.course.track.id != Calendar.SESSIONS[index] or sim.player.number != player:
		return {}
	if (
		sim.board.distance != laps(index)
		or sim.course.level != pace
		or sim.rules != rules
		or sim.preset != sky(index)
	):
		return {}
	var rows := []
	var stops := {}
	for car in sim.cars:
		stops[car.number] = car.visits
	for row in sim.board.order:
		if not row.done:
			return {}
		rows.append(
			{
				"number": row.number,
				"laps": row.laps,
				"road": row.road_place,
				"time": row.end_ms,
				"added": row.ruling.outstanding,
				"served": row.ruling.served,
				"dsq": row.ruling.disqualified,
				"best": row.best_ms,
				"lap": row.best_lap,
				"at": row.best_at_ms,
				"stops": stops[row.number]
			}
		)
	return {"session": Calendar.SESSIONS[index], "rows": rows}


func serialize(extra := {}) -> Dictionary:
	var data := options()
	data.year = Calendar.YEAR
	data.calendar = Calendar.SESSIONS
	data.results = []
	for race in results:
		var rows := []
		for row in race.rows:
			var saved := {"dsq": row.dsq}
			for key in FIELDS:
				saved[key] = row[key]
			rows.append(saved)
		data.results.append({"session": race.session, "rows": rows})
	if extra:
		data.results.append(extra)
	return data


static func integer(value, low: int, high: int) -> bool:
	return (
		typeof(value) in [TYPE_INT, TYPE_FLOAT]
		and value >= low
		and value <= high
		and value == int(value)
	)


static func equal_id(value, expected: int) -> bool:
	return integer(value, expected, expected)


func restore(data: Dictionary) -> bool:
	if not equal_id(data.get("year"), Calendar.YEAR) or not data.get("calendar") is Array:
		return false
	if data.calendar.size() != Calendar.SESSIONS.size():
		return false
	for i in Calendar.SESSIONS.size():
		if not equal_id(data.calendar[i], Calendar.SESSIONS[i]):
			return false
	if not data.get("results") is Array or data.results.size() > Calendar.SESSIONS.size():
		return false
	if not integer(data.get("player"), 1, 99) or not calendar.drivers.has(int(data.player)):
		return false
	if (
		not integer(data.get("distance"), 0, DISTANCES.size() - 1)
		or not integer(data.get("pace"), 0, Course.LEVELS.size() - 1)
	):
		return false
	if (
		not integer(data.get("rules"), 0, Ruling.LEVELS.size() - 1)
		or not integer(data.get("weather"), 0, MIXED)
	):
		return false
	player = int(data.player)
	distance = int(data.distance)
	pace = int(data.pace)
	rules = int(data.rules) as Ruling.Level
	weather = int(data.weather)
	results.clear()
	for race in data.results:
		if not race is Dictionary or not equal_id(race.get("session"), Calendar.SESSIONS[next]):
			return false
		if not race.get("rows") is Array or race.rows.size() != Standings.FIELD:
			return false
		if not valid_rows(race.rows, next):
			return false
		results.append(Standings.classify(race.rows, int(race.session), player))
	table = Standings.new(calendar, player, results)
	return true


func valid_rows(rows: Array, index: int) -> bool:
	var field := calendar.lineup(index, player)
	var seen := {}
	var road := {}
	var previous := {}
	var total := laps(index)
	var completed := false
	for row in rows:
		if not row is Dictionary or not row.get("dsq") is bool:
			return false
		for key in FIELDS:
			if not integer(row.get(key), 0, 2147483647):
				return false
			row[key] = int(row[key])
		if seen.has(row.number) or not field.drivers.has(row.number):
			return false
		seen[row.number] = true
		if row.road < 1 or row.road > rows.size() or road.has(row.road):
			return false
		road[row.road] = row
		if row.laps < 1 or row.laps > total or row.time <= 0 or row.stops > total:
			return false
		if row.laps == total:
			completed = true
		if row.lap > row.laps or row.at > row.time or row.best > row.at:
			return false
		if bool(row.best) != bool(row.lap) or bool(row.best) != bool(row.at):
			return false
		if previous and before(row, previous):
			return false
		previous = row
	# The finish order on the road breaks ties after penalties. Check
	# it against the times instead of relying on an arbitrary stored index.
	for i in range(2, rows.size() + 1):
		var a: Dictionary = road[i - 1]
		var b: Dictionary = road[i]
		if a.laps < b.laps:
			return false
		if a.laps == b.laps and (a.time > b.time or (a.time == b.time and a.number > b.number)):
			return false
	return completed


# Same order as the official game result, including the original crossing
# order for equal adjusted times. Reject inconsistent save files.
static func before(a: Dictionary, b: Dictionary) -> bool:
	if a.dsq != b.dsq:
		return not a.dsq
	if a.laps != b.laps:
		return a.laps > b.laps
	var a_ms: int = a.time + 1000 * a.added
	var b_ms: int = b.time + 1000 * b.added
	if a_ms != b_ms:
		return a_ms < b_ms
	return a.road < b.road
