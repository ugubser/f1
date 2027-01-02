extends RefCounted
## Calendar order is independent of the Drive shortcuts. A save owns its
## exact sequence of race sessions, including the original six-round tour.
const Catalog = preload("res://drive/catalog.gd")
const Roster = preload("res://drive/racing/roster.gd")
const YEAR := 2024
const SOURCE := "res://art/season_2024.json"
const SHORT := [9507, 9523, 9590, 9598, 9606, 9644]
const SHARED := {2: 43, 43: 2, 20: 50, 50: 20, 3: 30, 30: 3, 55: 38, 38: 55, 31: 61, 61: 31}
static var schedule := read_calendar()
static var SESSIONS := schedule.keys()
var sessions: Array
var events: Array[Roster] = []
var variants := {}
var drivers := {}
var numbers := []


static func read_calendar() -> Dictionary:
	var rows: Array = JSON.parse_string(FileAccess.get_file_as_string(SOURCE))
	var result := {}
	for row in rows:
		var id := int(row.session)
		assert(not result.has(id) and Catalog.entries[id].year == YEAR)
		result[id] = row
	result.make_read_only()
	return result


func _init(short_season := false):
	sessions = SHORT if short_season else SESSIONS
	for id in sessions:
		var roster := Roster.new(id)
		events.append(roster)
		for number in roster.drivers:
			var spec: Dictionary = roster.drivers[number]
			drivers[number] = {
				"name": roster.driver_name(number),
				"code": spec.code,
				"team": roster.team(number),
				"color": spec.color
			}
	numbers = drivers.keys()
	numbers.sort_custom(
		func(a, b):
			if drivers[a].code == drivers[b].code:
				return a < b
			return drivers[a].code < drivers[b].code
	)


func circuit(index: int) -> String:
	return Catalog.entries[sessions[index]].label


func date(index: int) -> String:
	return schedule[sessions[index]].date


func has_sprint(index: int) -> bool:
	return schedule[sessions[index]].has("sprint")


func lineup(index: int, player: int) -> Roster:
	var original := events[index]
	if original.drivers.has(player):
		return original
	var key := Vector2i(index, player)
	if not variants.has(key):
		var field := Roster.new(original.id)
		# Bearman drove #38 at Ferrari and #50 at Haas. If he keeps
		# either seat all year, the other team retains its regular driver.
		var duplicate := field.number_for(drivers[player].code)
		if duplicate:
			occupy(field, duplicate, SHARED[duplicate])
		var other: int = SHARED[player]
		# Melbourne had only one Williams. Never invent a 20th starting box.
		if field.id == 9488 and player in [2, 43]:
			other = 23
		occupy(field, other, player)
		variants[key] = field
	return variants[key]


func occupy(field: Roster, other: int, player: int):
	# The starting slot, chassis, garage and strategy stay with the seat.
	assert(field.team(other) == drivers[player].team)
	var seat: Dictionary = field.drivers[other]
	field.drivers.erase(other)
	seat.number = float(player)
	seat.code = drivers[player].code
	field.drivers[player] = seat
