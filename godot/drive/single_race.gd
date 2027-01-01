extends RefCounted
## Editable race choices. Browsing a different season, meeting or driver
## never mutates the paused simulation, its assets or the recording.
const Catalog = preload("res://drive/catalog.gd")
const Roster = preload("res://drive/racing/roster.gd")
const Race = preload("res://drive/racing/race.gd")
const CarSpec = Race.CarSpec
const Weather = preload("res://drive/racing/weather.gd")
const Ruling = preload("res://drive/racing/ruling.gd")
const Championship = preload("res://drive/campaign/championship.gd")
const Weekend = Championship.Weekend
var weekend: Weekend
var championship: Championship
var round_index := -1
var roster: Roster
var code: String
var number: int:
	get:
		return roster.number_for(code)
var distance := 2
var full: int:
	get:
		return roster.full_laps
var lineups := {}
var laps: int:
	get:
		return roster.sprint_laps if roster.sprint_laps else [1, 3, 10, full][distance]
var pace := 0
var performance: int = CarSpec.Mode.TEAMS
var rules := Ruling.Level.STANDARD
var weather := Weather.Mode.DRY
var drill := 0
var starting := ""
var change := ""
var stop := 0


func _init(field: Roster, driver := Roster.DEFAULT):
	roster = field
	lineups[field.id] = field
	code = field.drivers[driver].code


func enter_weekend(w: Weekend):
	weekend = w
	roster = w.field if w.timed else w.grid_for_race()
	code = roster.drivers[w.player].code
	distance = w.distance
	pace = w.pace
	performance = w.performance
	weather = w.weather as Weather.Mode
	rules = w.rules as Ruling.Level
	# A booked stop and tyre plan belong to one race, never to both grids.
	if w.stage != "GP":
		starting = ""
		change = ""
		stop = 0


func copy_settings(other):
	distance = other.distance
	pace = other.pace
	performance = other.performance
	rules = other.rules
	weather = other.weather
	drill = other.drill
	starting = other.starting
	change = other.change
	stop = other.stop


func years() -> Array:
	var result := []
	for row in Catalog.entries.values():
		if int(row.year) not in result:
			result.append(int(row.year))
	result.sort()
	return result


func events(year: int) -> Array:
	return Catalog.entries.keys().filter(func(id): return Catalog.entries[id].year == year)


func lineup(id: int) -> Roster:
	if not lineups.has(id):
		lineups[id] = Roster.new(id)
	return lineups[id]


func select_event(id: int):
	if not Catalog.entries.has(id) or id == roster.id:
		return
	roster = lineup(id)
	# Keep the distance category (including Full). A specific stop lap
	# belongs to the old track. Leave an absent driver's seat unclaimed.
	stop = 0


func select_driver(value: int):
	if roster.drivers.has(value):
		code = roster.drivers[value].code


func select_weather(value: int):
	if value != weather and value >= 0 and value < Weather.NAMES.size():
		weather = value as Weather.Mode
		starting = ""
		change = ""
		stop = 0


func read_race(sim: Race):
	assert(sim.course.track.id == roster.id)
	select_driver(sim.player.number)
	distance = sim.course.track.distances.find(sim.board.distance)
	pace = sim.course.level
	performance = sim.performance
	rules = sim.rules as Ruling.Level
	weather = sim.preset
	drill = sim.control.drill
	starting = sim.start_tyre
	change = sim.first_change
	stop = sim.pit.requested if not sim.tick else 0


func apply(sim: Race):
	assert(sim.player.number == number and sim.course.track.id == roster.id)
	sim.select_performance(performance)
	sim.course.set_level(sim.car, pace)
	sim.select_weather(weather)
	sim.select_rules(rules)
	sim.control.drill = drill
	if starting:
		sim.choose_start(starting)
	if change:
		sim.choose_next(change)
	if stop > 0 and stop < laps:
		sim.pit.book(stop)
