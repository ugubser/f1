extends RefCounted
## Store only the facts measured at the finish. The same validation and
## penalty ordering apply to Grand Prix and Sprint classifications.
const Race = preload("res://drive/racing/race.gd")
const Roster = preload("res://drive/racing/roster.gd")
const Standings = preload("res://drive/campaign/standings.gd")
const FIELDS := ["number", "laps", "road", "time", "added", "served", "best", "lap", "at", "stops"]


static func record(sim: Race, session: int) -> Dictionary:
	if not sim.finished or sim.cars.size() != sim.course.track.roster.grid.size():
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
	return {"session": session, "rows": rows}


static func facts(race: Dictionary) -> Dictionary:
	var rows := []
	for row in race.rows:
		var saved := {"dsq": row.dsq}
		for key in FIELDS:
			saved[key] = row[key]
		rows.append(saved)
	return {"session": race.session, "rows": rows}


static func integer(value, low: int, high: int) -> bool:
	return (
		typeof(value) in [TYPE_INT, TYPE_FLOAT]
		and value >= low
		and value <= high
		and value == int(value)
	)


static func equal_id(value, expected: int) -> bool:
	return integer(value, expected, expected)


static func valid_rows(rows: Array, field: Roster, total: int) -> bool:
	if rows.size() != field.grid.size():
		return false
	var seen := {}
	var road := {}
	var previous := {}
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
