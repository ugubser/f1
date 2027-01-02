extends RefCounted
## Rebuild both tables from final results. Points, ranks and winners are
## derived every time, so loading a save never awards a round twice.
const Calendar = preload("res://drive/campaign/calendar.gd")
const POINTS := [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]
const SPRINT := [8, 7, 6, 5, 4, 3, 2, 1]
const FIELD := 20


class Standing:
	var key  # Car number for a driver, constructor name for a team.
	var name: String
	var team: String
	var color: Color
	var rank := 0
	var points := 0
	var starts := 0
	var members := PackedStringArray()
	var results := PackedInt32Array()
	var wins: int:
		get:
			return results[0]
	var podiums: int:
		get:
			return results[0] + results[1] + results[2]

	func _init(id, title: String, info: Dictionary):
		key = id
		name = title
		team = info.team
		color = Color(info.color)
		results.resize(FIELD)

	func add(row: Dictionary):
		starts += 1
		if row.place:
			points += row.points
			results[row.place - 1] += 1

	func tied(other: Standing) -> bool:
		return points == other.points and results == other.results

	func ahead(other: Standing) -> bool:
		if points != other.points:
			return points > other.points
		for i in results.size():
			if results[i] != other.results[i]:
				return results[i] > other.results[i]
		# A stable display order is not a sporting tie-break.
		return name.naturalnocasecmp_to(other.name) < 0


# Car numbers address race rows. The same person can score for two
# constructors under two numbers, but has only one championship rank.
var people := {}
var drivers := {}
var teams := {}
var driver_order := []
var team_order := []


func _init(calendar: Calendar, player: int, results: Array, sprints := []):
	# Include substitutes only when their seat features in this season.
	# The first grid is visible before any scores have been posted.
	for n in calendar.lineup(0, player).drivers:
		enter(n, calendar.drivers[n])
	for race in results:
		for row in race.rows:
			var info: Dictionary = calendar.drivers[row.number]
			enter(row.number, info)
			drivers[row.number].add(row)
			teams[info.team].add(row)
	# Sprint points count for both titles. Grand Prix results alone
	# determine starts, wins, podiums and sporting countback.
	for sprint in sprints:
		for row in sprint.rows:
			var info: Dictionary = calendar.drivers[row.number]
			enter(row.number, info)
			drivers[row.number].points += row.points
			teams[info.team].points += row.points
	driver_order = rank(people)
	team_order = rank(teams)


func enter(number: int, info: Dictionary):
	if drivers.has(number):
		return
	if not people.has(info.code):
		people[info.code] = Standing.new(number, info.name, info)
	drivers[number] = people[info.code]
	if not teams.has(info.team):
		teams[info.team] = Standing.new(info.team, info.team, info)
	teams[info.team].members.append(info.code)


static func rank(table: Dictionary) -> Array:
	var order := table.values()
	order.sort_custom(func(a, b): return a.ahead(b))
	for i in order.size():
		var entry: Standing = order[i]
		entry.rank = i + 1
		if i and entry.tied(order[i - 1]):
			entry.rank = order[i - 1].rank
	return order


static func leaders(order: Array) -> Array:
	return order.filter(func(row): return row.rank == 1)


static func classify(rows: Array, session: int, player: int, sprint := false) -> Dictionary:
	# The simulation has settled the time penalties and disqualifications.
	# Every selected game distance is a complete scheduled race.
	var result := {"session": session, "rows": rows, "player": {}, "fastest": {}, "winner": {}}
	var awards := SPRINT if sprint else POINTS
	var place := 0
	for row in rows:
		row.place = 0
		row.points = 0
		row.bonus = false
		if row.number == player:
			result.player = row
		if row.dsq:
			continue
		place += 1
		row.place = place
		if place == 1:
			result.winner = row
		if place <= awards.size():
			row.points = awards[place - 1]
		var best: Dictionary = result.fastest
		if (
			row.best
			and (not best or row.best < best.best or (row.best == best.best and row.at < best.at))
		):
			result.fastest = row
	var fastest: Dictionary = result.fastest
	# A fastest lap outside the top ten earns no point for anyone.
	if not sprint and fastest and fastest.place <= POINTS.size():
		fastest.bonus = true
		fastest.points += 1
	return result
