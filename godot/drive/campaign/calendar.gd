extends RefCounted
## The six reviewed driving grids, in calendar order. Session keys, not
## indices in the Drive toolbar, identify rounds in a saved championship.
const Catalog = preload("res://drive/catalog.gd")
const Roster = preload("res://drive/racing/roster.gd")
const YEAR := 2024
const SESSIONS := [9507, 9523, 9590, 9598, 9606, 9644]
const DATES := ["5 May", "26 May", "1 Sep", "15 Sep", "22 Sep", "23 Nov"]
# Only these seats changed hands across the six Grands Prix.
const SHARED := {2: 43, 43: 2, 20: 50, 50: 20, 3: 30, 30: 3}
var events: Array[Roster] = []
var variants := {}
var drivers := {}
var numbers := []


func _init():
	for id in SESSIONS:
		assert(Catalog.entries.has(id) and Catalog.entries[id].year == YEAR)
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
	numbers.sort_custom(func(a, b): return drivers[a].code < drivers[b].code)


func circuit(index: int) -> String:
	return Catalog.entries[SESSIONS[index]].label


func lineup(index: int, player: int) -> Roster:
	var original := events[index]
	if original.drivers.has(player):
		return original
	# Keep the slot, teammate, launch, garage and strategy of the occupied
	# seat. Never edit a shared event, a Single Race grid or a recording.
	var key := Vector2i(index, player)
	if not variants.has(key):
		var other: int = SHARED[player]
		assert(original.drivers.has(other) and original.team(other) == drivers[player].team)
		var field := Roster.new(original.id)
		var seat: Dictionary = field.drivers[other]
		field.drivers.erase(other)
		seat.number = float(player)
		seat.code = drivers[player].code
		field.drivers[player] = seat
		variants[key] = field
	return variants[key]
