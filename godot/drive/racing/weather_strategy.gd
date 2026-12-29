extends RefCounted
## The engineer and rival teams see the same track state and short forecast.
## A recommendation never changes the human driver's tyres or calls a stop.
const Weather = preload("res://drive/racing/weather.gd")
const Course = preload("res://drive/racing/course.gd")
const Entry = preload("res://drive/racing/entry.gd")
const Stint = preload("res://drive/racing/stint.gd")
var course: Course
var weather: Weather
var bays := {}
var advice := ""
var changes := 0


func _init(route: Course, conditions: Weather):
	course = route
	weather = conditions
	# The recorded retirement has no bay. Use the same team garage.
	for source in course.grid:
		if source.strategy:
			bays[source.chassis] = source.strategy[0].bay


func prepare(driver: Entry):
	# Never edit the strategy dictionaries from the recorded race.
	driver.plan = []
	if not driver.row.pit_launch:
		driver.pit_start = INF
	driver.box = bays[driver.spec.chassis]
	if weather.rain > .15:
		driver.stint.fit("WET" if weather.rain > .62 else "INTERMEDIATE", true)
	driver.stint.contact_patch(weather.surface.sample(driver.station, driver.lane), 0.)


func recommend(driver: Entry) -> String:
	var lap := driver.row.laps + 1
	var left := weather.laps - lap
	if driver.row.pit or driver.row.done or left <= 0:
		return ""
	var tyre := driver.stint
	# Different appetites for an early switch. Use hysteresis so a small
	# change at the crossover never sends a car straight back into the box.
	var bias := 0. if driver.human else ((driver.number * 7) % 13 - 6) * .011
	var next := weather.outlook(.24 + bias * 2.)
	var film := .58 * weather.surface.mean + .42 * next + bias
	var choice := tyre.compound
	var worn := tyre.estimate_laps() < 1.15 + bias and tyre.wear > .55
	# An undercut on intermediates can pay off just before a shower.
	# Other teams wait for visible water, especially on a fresh set.
	if not driver.human and bias > .018 and weather.outlook(.5) > .37:
		film = maxf(film, .23)
	if film > .64 or (tyre.compound == "WET" and film > .54):
		choice = "WET"
	elif film > .22 or (tyre.treaded and film > .135):
		choice = "INTERMEDIATE"
	elif tyre.treaded:
		choice = "SOFT" if left * tyre.wear_rate <= 12. else "MEDIUM"
	var forced := driver.row.ruling.need_change and left == 1
	# With only a brief crossover left, keep the current rain tyre
	# instead of buying two pit transits on consecutive laps.
	if tyre.treaded and not worn and choice != tyre.compound:
		var window := 1.9 if weather.laps == course.track.full_laps else 1.1
		if choice == "INTERMEDIATE" and weather.outlook(window) < .08:
			return ""
		if choice == "WET" and bias < -.022 and weather.outlook(.95) < .74:
			return ""
	if choice == tyre.compound and not forced and not worn:
		return ""
	if (worn or forced) and not tyre.treaded and choice == tyre.compound:
		choice = "HARD" if tyre.compound != "HARD" else "MEDIUM"
	return choice


func plan(player: Entry, rivals: Array[Entry], available: int):
	advice = recommend(player) if available == player.row.laps + 1 else ""
	for driver in rivals:
		if driver.row.done or driver.row.pit:
			continue
		var to_fork := driver.row.laps * course.length + course.track.pit_in - driver.row.progress
		if to_fork > 2100. or to_fork < 390.:
			continue
		var choice := recommend(driver)
		var scheduled := driver.plan.size() > driver.stop_index
		if scheduled and driver.plan[-1].compound == choice:
			continue
		if scheduled:
			driver.plan.pop_back()
		elif not choice:
			continue
		if choice:
			var visit := {
				"lap": driver.row.laps + 1,
				"compound": choice,
				"bay": driver.box,
				"stationary": 2400 + (driver.number * 59) % 650,
			}
			driver.plan.append(visit)
		changes += 1
		course.schedule(driver, weather.laps)
