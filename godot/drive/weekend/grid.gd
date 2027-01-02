extends RefCounted
## Sporting decisions belong to a particular grid and car, including
## the reserve driver filling that seat in a simulated championship.
const Roster = preload("res://drive/racing/roster.gd")
const BACK := 16
const DISQUALIFIED := 100
const PIT := 101
# Verified against the starting grids published for each meeting.
const DECISIONS := {
	9484: {11: [3, "Impeding"], 24: [PIT, "Parc fermé"]},
	9664: {2: [PIT, "Parc fermé"]},
	9502: {77: [3, "Driving slowly"], 23: [PIT, "Parc fermé"]},
	9498: {3: [3, "Safety car offence"]},
	9511: {81: [3, "Impeding"], 14: [PIT, "Parc fermé"]},
	9519: {27: [DISQUALIFIED, "Rear wing"], 20: [DISQUALIFIED, "Rear wing"]},
	9527: {31: [5, "Collision"], 77: [PIT, "Parc fermé"], 24: [PIT, "Parc fermé"]},
	9535: {11: [3, "Unsafe car"], 2: [3, "Impeding"], 23: [PIT, "Parc fermé"]},
	9545: {23: [PIT, "Parc fermé"]},
	9541: {24: [PIT, "Parc fermé"]},
	9554: {10: [BACK, "Power unit"], 11: [PIT, "Parc fermé"]},
	9562: {10: [PIT, "Power unit"]},
	9570: {1: [10, "Power unit"], 22: [BACK, "Power unit"]},
	9578: {44: [3, "Impeding"], 23: [DISQUALIFIED, "Floor"], 20: [PIT, "Power unit"]},
	9594:
	{
		24: [BACK, "Power unit"],
		10: [DISQUALIFIED, "Fuel flow"],
		44: [PIT, "Power unit"],
		31: [PIT, "Power unit"]
	},
	9612: {23: [PIT, "Parc fermé"]},
	9608: {30: [BACK, "Power unit"], 63: [PIT, "Parc fermé"]},
	9621: {31: [PIT, "Parc fermé"]},
	9631: {14: [PIT, "Parc fermé"], 18: [PIT, "Parc fermé"], 24: [PIT, "Parc fermé"]},
	9627: {1: [5, "Power unit"], 55: [PIT, "Power unit"]},
	9640: {77: [5, "Power unit"], 43: [PIT, "Car changes"]},
	9650: {11: [PIT, "Parc fermé"], 43: [PIT, "Parc fermé"]},
	9646: {1: [1, "Driving slowly"]},
	9658: {27: [3, "Pit exit"], 16: [10, "Power unit"], 23: [5, "Gearbox"], 43: [5, "Gearbox"]},
}
# Last positions of the Sprint grid. The Grand Prix can have a different
# number of pit starters. These are game estimates on each surveyed lane.
const SPRINT_BOXES := {
	9673: [{"station": 5368, "offset": 2.75}],
	9507: [{"pitIndex": 525, "releaseMs": 10500}],
	9550: [{"pitIndex": 623, "releaseMs": 9250}],
	9617: [{"pitIndex": 710, "releaseMs": 8750}],
	9636: [
		{"pitIndex": 696, "releaseMs": 10500},
		{"pitIndex": 685, "releaseMs": 11250},
		{"pitIndex": 674, "releaseMs": 12000}
	],
	9655: [{"pitIndex": 1035, "releaseMs": 10000}, {"pitIndex": 1024, "releaseMs": 10750}],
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
	return "1 place" if penalty == 1 else "%d places" % penalty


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
	# Exclusion changes the qualifying classification itself. Apply
	# place drops to the corrected positions (Albon / Hamilton at Zandvoort).
	var classified := []
	for n in order:
		if rulings.get(n, [0])[0] == DISQUALIFIED:
			excluded.append(n)
		else:
			classified.append(n)
	for i in range(classified.size() - 1, -1, -1):
		var car: int = classified[i]
		var places: int = rulings.get(car, [0])[0]
		if places == PIT:
			pit.push_front(car)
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
			var boxes: Array = SPRINT_BOXES[field.id]
			var index := i - (numbers.size() - boxes.size())
			if index >= 0:
				car.box = boxes[index].duplicate()
		grid.grid.append(car)
		grid.drivers[n] = car
	return grid
