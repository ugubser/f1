extends RefCounted
## A seat belongs to one reviewed event. Driver codes identify people across
## meetings. The event supplies their number, livery, start and teammate.
const Venues = preload("res://venues.gd")
const Vehicle = preload("res://replay/vehicle.gd")
const DEFAULT := 16
const NAMES := {
	"ALB": "Alexander Albon",
	"ALO": "Fernando Alonso",
	"BEA": "Oliver Bearman",
	"BOT": "Valtteri Bottas",
	"COL": "Franco Colapinto",
	"DOO": "Jack Doohan",
	"GAS": "Pierre Gasly",
	"HAM": "Lewis Hamilton",
	"HUL": "Nico Hülkenberg",
	"LAW": "Liam Lawson",
	"LEC": "Charles Leclerc",
	"MAG": "Kevin Magnussen",
	"NOR": "Lando Norris",
	"OCO": "Esteban Ocon",
	"PER": "Sergio Pérez",
	"PIA": "Oscar Piastri",
	"RIC": "Daniel Ricciardo",
	"RUS": "George Russell",
	"SAI": "Carlos Sainz",
	"SAR": "Logan Sargeant",
	"STR": "Lance Stroll",
	"TSU": "Yuki Tsunoda",
	"VER": "Max Verstappen",
	"ZHO": "Zhou Guanyu"
}
var id: int
var year: int
var full_laps: int
var sprint_laps := 0
var corners: int
var grid: Array
var drivers := {}
var teams := {}


func _init(session: int, course: Dictionary = {}):
	id = session
	year = Venues.reference_year(id)
	var directory := "res://art/%s/" % Venues.RACES[id].slug
	if not course:
		course = JSON.parse_string(FileAccess.get_file_as_string(directory + "course.json"))
	assert(course.session == id and not course.has("draft"))
	full_laps = int(course.full_laps)
	# The Hungaroring includes 1A and 12A as extra navigation markers.
	corners = int(course.get("numbered_turns", course.turns.size()))
	var data: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(directory + "opponents.json")
	)
	assert(data.session == id and not data.has("draft"))
	grid = data.grid
	for key in Vehicle.catalog:
		if key.begins_with(str(year) + "/"):
			teams[Vehicle.catalog[key].chassis] = key.get_slice("/", 1)
	for i in grid.size():
		var entry: Dictionary = grid[i]
		var number := int(entry.number)
		assert(entry.slot == i + 1 and not drivers.has(number))
		assert(entry.chassis in teams and entry.code in NAMES)
		assert(float(number) in Vehicle.catalog["%d/%s" % [year, teams[entry.chassis]]].numbers)
		drivers[number] = entry


func teammate(number: int) -> Dictionary:
	var driver: Dictionary = drivers[number]
	for entry in grid:
		if entry.chassis == driver.chassis and entry.number != number:
			return entry
	return {}


func teammate_name(number: int) -> String:
	var other := teammate(number)
	return driver_name(other.number) if other else "No teammate"


func teammate_label(number: int) -> String:
	return "Teammate    " + teammate_name(number) if teammate(number) else "Single entry"


func team(number: int) -> String:
	return teams[drivers[number].chassis]


func driver_name(number: int) -> String:
	return NAMES[drivers[number].code]


func number_for(code: String) -> int:
	for entry in grid:
		if entry.code == code:
			return int(entry.number)
	return 0


static func start_label(spec: Dictionary) -> String:
	return "Pit lane" if spec.box.has("pitIndex") else "P%d" % spec.slot
