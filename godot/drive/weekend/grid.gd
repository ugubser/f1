extends RefCounted
## Sporting decisions belong to a particular grid and car, including
## the reserve driver filling that seat in a simulated championship.
const Roster = preload("res://drive/racing/roster.gd")
const BACK := 16
const DISQUALIFIED := 100
const PIT := 101
# Verified against the starting grids published for each meeting.
const DECISIONS := {
	9502: {77: [3, "Driving slowly"], 23: [PIT, "Parc fermé"]},
	9498: {3: [3, "Safety car offence"]},
	9519: {27: [DISQUALIFIED, "Rear wing"], 20: [DISQUALIFIED, "Rear wing"]},
	9594:
	{
		24: [BACK, "Power unit"],
		10: [DISQUALIFIED, "Fuel flow"],
		44: [PIT, "Power unit"],
		31: [PIT, "Power unit"]
	},
	9640: {77: [5, "Power unit"], 43: [PIT, "Car changes"]},
}


static func decisions(session: int, seats: Dictionary) -> Dictionary:
	var rules := {}
	for original in DECISIONS.get(session, {}):
		rules[seats[original]] = DECISIONS[session][original]
	return rules


static func note(decision: Array) -> String:
	if not decision:
		return ""
	var penalty := int(decision[0])
	if penalty == PIT:
		return "Pit lane"
	if penalty == DISQUALIFIED:
		return "Q DSQ"
	if penalty >= BACK:
		return "Back"
	return "%d places" % penalty


static func allocate(
	order: Array, rulings: Dictionary, unclassified: Array, practice: Array
) -> Array:
	# Article 42.3. Allocate temporary positions from the slower end so
	# collisions leave the slower qualifier at the requested position.
	var temporary := {}
	var free := []
	var back := []
	var exception := []
	var excluded := []
	var pit := []
	for i in range(order.size() - 1, -1, -1):
		var car: int = order[i]
		var places: int = rulings.get(car, [0])[0]
		if places == PIT:
			pit.push_front(car)
		elif places == DISQUALIFIED:
			excluded.append(car)
		elif car in unclassified:
			exception.append(car)
		elif places >= BACK:
			back.push_front(car)
		elif places > 0:
			var at := i + places
			while temporary.has(at):
				at -= 1
			temporary[at] = car
		else:
			free.push_front(car)
	var ranked := []
	for i in order.size() + BACK:
		if temporary.has(i):
			ranked.append(temporary[i])
		elif free:
			ranked.append(free.pop_front())
	# The simulator grants permission to start to every unclassified car.
	for group in [exception, excluded]:
		group.sort_custom(func(a, b): return practice.find(a) < practice.find(b))
	# The recorded pit queue has a fixed order and measured release slots.
	pit.sort_custom(func(a, b): return rulings.keys().find(a) < rulings.keys().find(b))
	return ranked + back + exception + excluded + pit


static func assemble(field: Roster, numbers: Array, sprint_laps: int) -> Roster:
	# Move each car with its team, service bay and strategy into its new
	# slot. Never mutate the event lineup or a campaign's shared seat.
	var grid := Roster.new(field.id)
	grid.sprint_laps = sprint_laps
	grid.grid = []
	grid.drivers.clear()
	for i in numbers.size():
		var n: int = numbers[i]
		var car: Dictionary = field.drivers[n].duplicate(true)
		car.slot = i + 1
		car.box = field.grid[i].box.duplicate()
		if sprint_laps:
			car.compound = "MEDIUM"
			if i == 19:
				# Miami. Wait beyond the pit limiter and upstream of the first gate.
				# The hold and launch point are game estimates on the surveyed lane.
				car.box = {"pitIndex": 525, "releaseMs": 10500}
		grid.grid.append(car)
		grid.drivers[n] = car
	return grid
