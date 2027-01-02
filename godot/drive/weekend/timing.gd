extends RefCounted
## Offline session targets, fixed before the first run. Use the spread
## of the actual field, with a baseline reachable in this driving model.
const Roster = preload("res://drive/racing/roster.gd")
const CarSpec = preload("res://drive/racing/performance.gd")
const FILE := "res://art/weekends.json"
const LAPS := "res://art/performance_laps.json"
static var book: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FILE))
static var laps: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LAPS))
const MINUTES := {
	"FP1": 60, "FP2": 60, "FP3": 60, "SQ1": 12, "SQ2": 10, "SQ3": 8, "Q1": 18, "Q2": 15, "Q3": 12
}
var field: Roster
var player: int
var pace: int
var performance: int
var source: Dictionary
var seats := {}
var originals := {}


func _init(roster: Roster, driver: int, level: int, mode := CarSpec.Mode.TEAMS):
	field = roster
	player = driver
	pace = level
	performance = mode
	source = book[str(field.id)]
	for i in field.grid.size():
		var reference := int(source.qualifying.grid[i])
		var car := int(field.grid[i].number)
		seats[reference] = car
		originals[car] = reference


static func compound(code: String) -> String:
	return "MEDIUM" if code.begins_with("FP") or code in ["SQ1", "SQ2"] else "SOFT"


static func cutoff(code: String) -> int:
	if code.begins_with("FP"):
		return 0
	return [0, 15, 10, 1][int(code.right(1))]


func session(code: String) -> Dictionary:
	return source.shootout if code.begins_with("S") else source.qualifying


func convert(numbers: Array) -> Array:
	return numbers.map(func(n): return seats[int(n)])


func times(code: String) -> Dictionary:
	var i := int(code.right(1)) - 1
	return source.practice[i].times if code.begins_with("FP") else session(code).times[i]


func recorded_ms(code: String, n: int) -> int:
	var rows := times(code)
	var seat: int = originals[n]
	# Follow the seat through a practice substitution. An absent driver
	# or one who set no time gets no recorded lap.
	if code.begins_with("FP"):
		var session_data: Dictionary = source.practice[int(code.right(1)) - 1]
		seat = int(session_data.get("drivers", {}).get(str(seat), seat))
	return int(rows.get(str(seat), 0))


func baseline(code: String) -> Array:
	var times_ms: Array = laps[str(field.id)].equal[int(compound(code) == "SOFT")][mini(pace, 1)]
	return times_ms.map(func(t): return int(t))


func sectors(code: String, target_ms: int) -> Array:
	var t := baseline(code)
	return [
		roundi(float(t[0]) * target_ms / t[2]), roundi(float(t[1]) * target_ms / t[2]), target_ms
	]


static func reference_ms(id: int, chassis: String, mode: int, level: int, soft := true) -> int:
	var assist := mini(level, 1)
	if mode == CarSpec.Mode.TEAMS:
		return int(laps[str(id)][chassis][2 * int(soft) + assist])
	return int(laps[str(id)].equal[int(soft)][assist][2])


func simulated_ms(code: String, n: int, fastest: float, ms: int) -> int:
	var car: Dictionary = field.drivers[n]
	# Isolate form from team pace. A quicker recorded lap than the other
	# car in the same garage counts, a faster chassis does not count twice.
	var other := field.teammate(n)
	var mate := recorded_ms(code, int(other.number)) if other else 0
	var form := 0.
	if mate and recorded_ms(code, n):
		form = clampf(float(ms - mate) / fastest * .25, -.003, .003)
	var offset := form - CarSpec.driver_gain(n, true)
	if pace == 2:
		# GP with equal cars retains the event's level of difficulty.
		return roundi(fastest * (1.003 + offset))
	var lap := reference_ms(field.id, car.chassis, performance, pace, compound(code) == "SOFT")
	var margin := .003 if code.begins_with("FP") else .0015 - .001 * (int(code.right(1)) - 1)
	return roundi(lap * (1. + offset + margin - .0005 * pace))


func promoted_ms(code: String, n: int, fastest: float) -> int:
	# A driver knocked out earlier in the recording can advance twice in
	# the game. Stop at the last segment they actually contested. If they
	# ran there without a valid time, keep the no-time result.
	var phase := int(code.right(1))
	var place: int = session(code).order.find(float(originals[n]))
	while phase > 1 and place >= (15 if phase == 2 else 10):
		phase -= 1
		var earlier := code.left(-1) + str(phase)
		var last := recorded_ms(earlier, n)
		if last:
			var prior: Array = times(earlier).values().filter(func(v): return v > 0)
			return roundi(fastest * last / prior.min())
		if performance == CarSpec.Mode.LEGACY:
			break
	return 0


func targets(code: String, participants: Array) -> Dictionary:
	var base := baseline(code)
	var marks: Array = times(code).values().filter(func(v): return v > 0)
	var fastest: float = marks.min()
	var aim: float = fastest if pace == 2 else base[2]
	# Reconstruct previous saves with exactly their original formula.
	var ratio: float = [0.997, 0.995, 1.0][pace] * aim / fastest
	var result := {}
	for n in participants:
		var ms := recorded_ms(code, n)
		if not ms and not code.begins_with("FP"):
			ms = promoted_ms(code, n, fastest)
		if (
			not ms
			or performance == CarSpec.Mode.LEGACY
			or (pace == 2 and performance == CarSpec.Mode.TEAMS)
		):
			result[n] = roundi(ms * ratio)
		else:
			result[n] = simulated_ms(code, n, fastest, ms)
	return result


static func order(
	participants: Array, marks: Dictionary, driver: int, at: int, attempted := true
) -> Array:
	var result := participants.duplicate()
	# Preserve the earlier setter for ties. Rivals set one benchmark after
	# a simulated out-lap. Remaining ties retain entry order.
	result.sort_custom(
		func(a, b):
			if a == b:
				return false
			var ma: int = marks[a]
			var mb: int = marks[b]
			if ma != mb:
				return ma > 0 and (mb == 0 or ma < mb)
			# In Q2 and Q3, a deleted attempt takes precedence over
			# staying in the garage. Other ties use the previous order.
			if not ma and not attempted and (a == driver or b == driver):
				return b == driver
			if ma and (a == driver or b == driver):
				var other_at := ma + 45000
				if at != other_at:
					return (a == driver) == (at < other_at)
			return participants.find(a) < participants.find(b)
	)
	return result
