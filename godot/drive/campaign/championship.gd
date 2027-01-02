extends RefCounted
## One local season. Only a fully classified race may advance the calendar.
## Save facts about each crossing and recalculate points on load.
const Calendar = preload("res://drive/campaign/calendar.gd")
const Standings = preload("res://drive/campaign/standings.gd")
const Race = preload("res://drive/racing/race.gd")
const Ruling = preload("res://drive/racing/ruling.gd")
const Course = preload("res://drive/racing/course.gd")
const CarSpec = Course.CarSpec
const DISTANCES := [1, 3, 10, 0]
const MIXED := 5
# A fixed game forecast for each event. Keep the original six forecasts
# unchanged when loading a previous championship.
const FORECAST := {9531: 2, 9558: 1, 9574: 1, 9582: 1, 9590: 1, 9606: 2, 9636: 2}
const Finish = preload("res://drive/campaign/finish.gd")
const Weekend = preload("res://drive/weekend/meeting.gd")
var weekends := false
var meetings := []
var current: Weekend:
	get:
		return meetings[next] if weekends and meetings.size() > next else null
var scored: bool:
	get:
		return next > 0 or (current and current.sprint)
var calendar: Calendar
var slot := 0
var revision := 0
var player := 16
var distance := 2
var pace := 0
var performance: int = CarSpec.Mode.TEAMS
var rules := Ruling.Level.STANDARD
var weather := 0
var results := []
var table: Standings
var next: int:
	get:
		return results.size()
var finished: bool:
	get:
		return next == calendar.sessions.size()
var info: Dictionary:
	get:
		return calendar.drivers[player]


func _init(schedule: Calendar, position: int):
	calendar = schedule
	slot = position


func laps(index: int) -> int:
	return DISTANCES[distance] if DISTANCES[distance] else calendar.events[index].full_laps


func sky(index: int) -> int:
	return FORECAST.get(calendar.sessions[index], 0) if weather == MIXED else weather


func options() -> Dictionary:
	return {
		"player": player,
		"distance": distance,
		"pace": pace,
		"performance": performance,
		"rules": rules,
		"weather": weather,
		"weekends": weekends
	}


func result(sim: Race, index: int) -> Dictionary:
	if (
		finished
		or index != next
		or not sim.finished
		or sim.cars.size() != calendar.events[index].grid.size()
	):
		return {}
	if sim.course.track.id != calendar.sessions[index] or sim.player.number != player:
		return {}
	if (
		sim.board.distance != laps(index)
		or sim.course.level != pace
		or sim.performance != performance
		or sim.rules != rules
		or sim.preset != sky(index)
	):
		return {}
	if sim.sprint or (weekends and not current.matches(sim)):
		return {}
	return Finish.record(sim, calendar.sessions[index])


func serialize(extra := {}) -> Dictionary:
	var data := options()
	if performance == CarSpec.Mode.LEGACY:
		data.erase("performance")
	data.year = Calendar.YEAR
	data.calendar = calendar.sessions.duplicate()
	data.results = []
	for race in results:
		data.results.append(Finish.facts(race))
	if extra:
		data.results.append(extra)
	if weekends:
		data.meetings = []
		for weekend in meetings:
			data.meetings.append(weekend.log.duplicate(true))
		if extra and data.results.size() < calendar.sessions.size():
			data.meetings.append([])
	else:
		data.erase("weekends")
	return data


func restore(data: Dictionary) -> bool:
	if not Finish.equal_id(data.get("year"), Calendar.YEAR) or not data.get("calendar") is Array:
		return false
	if data.calendar.size() != calendar.sessions.size():
		return false
	for i in calendar.sessions.size():
		if not Finish.equal_id(data.calendar[i], calendar.sessions[i]):
			return false
	if not data.get("results") is Array or data.results.size() > calendar.sessions.size():
		return false
	if not Finish.integer(data.get("player"), 1, 99) or not calendar.drivers.has(int(data.player)):
		return false
	if (
		not Finish.integer(data.get("distance"), 0, DISTANCES.size() - 1)
		or not Finish.integer(data.get("pace"), 0, Course.LEVELS.size() - 1)
	):
		return false
	if (
		not Finish.integer(data.get("rules"), 0, Ruling.LEVELS.size() - 1)
		or not Finish.integer(data.get("weather"), 0, MIXED)
	):
		return false
	player = int(data.player)
	distance = int(data.distance)
	pace = int(data.pace)
	rules = int(data.rules) as Ruling.Level
	weather = int(data.weather)
	# Pre-G62 meetings derive their knockouts from the original targets.
	# Replaying their logs under another set of rules can change the grid.
	if calendar.sessions != Calendar.SHORT and not data.has("performance"):
		return false
	if (
		data.has("performance")
		and not Finish.integer(data.performance, 0, CarSpec.CHOICES.size() - 1)
	):
		return false
	performance = int(data.get("performance", CarSpec.Mode.LEGACY))
	if not data.get("weekends", false) is bool:
		return false
	weekends = data.get("weekends", false)
	results.clear()
	meetings.clear()
	for race in data.results:
		if (
			not race is Dictionary
			or not Finish.equal_id(race.get("session"), calendar.sessions[next])
		):
			return false
		if (
			not race.get("rows") is Array
			or not Finish.valid_rows(race.rows, calendar.lineup(next, player), laps(next))
		):
			return false
		results.append(Standings.classify(race.rows, int(race.session), player))

	var sprints := []
	if weekends:
		# One log per Grand Prix, plus the current meeting until the finale.
		var count := mini(next + 1, calendar.sessions.size())
		if not data.get("meetings") is Array or data.meetings.size() != count:
			return false
		for i in count:
			var w := Weekend.new(
				calendar.lineup(i, player), player, distance, pace, rules, sky(i), performance
			)
			if not w.restore(data.meetings[i]):
				return false
			if i < next:
				if w.stage != "GP":
					return false
				w.finish_race(results[i])
			if w.sprint:
				sprints.append(w.sprint)
			meetings.append(w)
	elif data.has("meetings"):
		return false
	table = Standings.new(calendar, player, results, sprints)
	return true
