extends SceneTree
## Fast checks with no renderer, credentials, replay server or game profile.
const Saves = preload("res://drive/campaign/saves.gd")
const Championship = Saves.Championship
const Calendar = Saves.Calendar
const Standings = Championship.Standings
const Roster = Calendar.Roster
# Independent scoring fixtures. Only the top ten and fastest-lap numbers
# come from the 2024 race result and fastest lap tables at
# https://www.formula1.com/en/results/2024/races . The non-scoring order
# and all times are synthetic. No standings fixture is used in play.
const FINISHERS := [
	[4, 1, 16, 11, 55, 44, 22, 63, 14, 31],
	[16, 81, 55, 4, 63, 1, 44, 22, 23, 10],
	[16, 81, 4, 55, 44, 1, 63, 11, 23, 20],
	[81, 16, 63, 4, 1, 14, 23, 43, 44, 50],
	[4, 1, 81, 63, 16, 44, 55, 14, 27, 11],
	[63, 44, 55, 16, 1, 4, 81, 27, 22, 11]
]
const FASTEST := [81, 44, 4, 4, 3, 4]
const DRIVERS := {
	1: 72,
	4: 100,
	10: 1,
	11: 18,
	14: 14,
	16: 105,
	20: 1,
	22: 12,
	23: 10,
	27: 6,
	31: 1,
	43: 4,
	44: 53,
	50: 1,
	55: 58,
	63: 72,
	81: 82
}
const TEAMS := {
	"McLaren": 182,
	"Ferrari": 163,
	"Mercedes": 125,
	"Red Bull Racing": 90,
	"Aston Martin": 14,
	"Williams": 14,
	"RB": 12,
	"Haas F1 Team": 8,
	"Alpine": 2,
	"Kick Sauber": 0
}
var checks := 0
var failures := 0
# These fixed scoring and save fixtures cover the original six meetings.
var calendar := Calendar.new(true)
var options := {"player": 16, "distance": 2, "pace": 0, "rules": 1, "weather": 0}
var root_dir := "user://campaign-test-%d" % OS.get_process_id()


func check(ok: bool, label: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(label)


func _initialize():
	lineups()
	scoring()
	tiebreaks()
	invalid_records()
	saving()
	print("Campaign rules and saves • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))


func lineups():
	check(calendar.numbers.size() == 23, "Driver list")
	check(calendar.sessions == [9507, 9523, 9590, 9598, 9606, 9644], "Chronological calendar")
	var changes := 0
	for i in calendar.sessions.size():
		var actual := calendar.events[i]
		var initial := JSON.stringify(actual.grid)
		for player in calendar.numbers:
			var lineup := calendar.lineup(i, player)
			var who: Dictionary = calendar.drivers[player]
			check(lineup.number_for(who.code) == player, "No reserved driver")
			check(
				lineup.driver_name(player) == who.name and lineup.team(player) == who.team,
				"Incorrect car"
			)
			check(lineup.drivers.size() == 20 and lineup.grid.size() == 20, "Incomplete field")
			var totals := {}
			for j in 20:
				var spec: Dictionary = lineup.grid[j]
				var original: Dictionary = actual.grid[j]
				var n := int(spec.number)
				check(
					lineup.drivers[n] == spec and lineup.number_for(spec.code) == n,
					"Index/seat mismatch"
				)
				check(
					(
						spec.box == original.box
						and spec.slot == original.slot
						and spec.chassis == original.chassis
					),
					"Moved a start"
				)
				if n != int(original.number):
					changes += 1
					check(
						n == player and original.number == Calendar.SHARED[player],
						"Unrelated substitution"
					)
				var team := lineup.team(n)
				totals[team] = totals.get(team, 0) + 1
			check(totals.size() == 10 and totals.values().count(2) == 10, "Unpaired constructors")
			check(lineup.teammate(player).number != player, "Teammate")
		check(
			JSON.stringify(actual.grid) == initial and actual.grid == Roster.new(actual.id).grid,
			"Changed authentic grid"
		)
	check(changes == 18, "Expected 120 original and 18 substitute seats")
	check(calendar.lineup(5, 2).drivers[2].box.has("pitIndex"), "Vegas substitute pit start")
	var test := Saves.new()
	test.calendar = calendar
	for distance in 4:
		var choices := options.duplicate()
		choices.distance = distance
		choices.weather = Championship.MIXED
		check(test.create(0, choices, true), "In-memory save")
		for i in 6:
			var s := test.slots[0]
			check(s.laps(i) == [1, 3, 10, calendar.events[i].full_laps][distance], "Race length")
			check(s.sky(i) == [0, 0, 1, 0, 2, 0][i], "Scripted weather")
	check(
		test.directory == "" and test.slots[0].table.driver_order.size() == 20,
		"Fresh in-memory profile"
	)


func race(index: int) -> Dictionary:
	var order: Array = FINISHERS[index].duplicate()
	for n in calendar.events[index].drivers:
		if not n in order:
			order.append(n)
	var rows := []
	for i in order.size():
		var n: int = order[i]
		rows.append(
			{
				"number": n,
				"laps": 10,
				"time": 1000000 + i * 1000,
				"road": i + 1,
				"dsq": false,
				"added": 0,
				"served": 0,
				"best": 87000 if n == FASTEST[index] else 88000 + i,
				"lap": 7,
				"at": 700000 + i * 500,
				"stops": 1
			}
		)
	return {"session": calendar.sessions[index], "rows": rows}


func fixture(count: int) -> Dictionary:
	var data := Championship.new(calendar, 0).serialize()
	for i in count:
		data.results.append(race(i))
	return data


func scoring():
	var s := Championship.new(calendar, 0)
	check(s.restore(fixture(6)), "Six valid classifications")
	if not s.finished:
		return
	check(
		s.table.driver_order.size() == 23 and s.table.team_order.size() == 10, "All point scorers"
	)
	var total := 0
	for i in 6:
		var classified: Dictionary = s.results[i]
		var bonus := i not in [0, 4]
		check(
			classified.fastest.number == FASTEST[i] and classified.fastest.bonus == bonus,
			"Fastest bonus"
		)
		check(classified.winner.number == FINISHERS[i][0], "Wrong winner")
		var pts := 0
		for row in classified.rows:
			pts += row.points
		check(pts == 101 + int(bonus), "Round points")
	for driver in s.table.driver_order:
		total += driver.points
		check(driver.points == DRIVERS.get(driver.key, 0), driver.name + " points")
	for team in s.table.team_order:
		check(team.points == TEAMS[team.key] and team.starts == 12, team.name + " both cars")
	check(total == 610 and s.table.drivers[16].wins == 2, "Season total")
	check(s.table.drivers[63].rank == 4 and s.table.drivers[1].rank == 5, "Wins countback")
	check(
		s.table.teams["Aston Martin"].rank == 5 and s.table.teams.Williams.rank == 6,
		"Sixths countback"
	)
	check(s.table.drivers[50].starts == 1 and s.table.drivers[43].starts == 4, "Substitute starts")
	var copy := s.serialize()
	check(
		not copy.results[0].rows[0].has("points") and not copy.has("table"), "Score trusted on disk"
	)
	copy.results[0].rows[0].points = 999
	var restored := Championship.new(calendar, 0)
	check(restored.restore(copy) and restored.table.drivers[4].points == 100, "Recompute on read")
	var sample := fixture(1)
	var rows: Array = sample.results[0].rows
	var first: Dictionary = rows.pop_front()
	first.added = 5
	first.served = 5
	# Tie with the sixth finisher. Earlier on the road wins.
	rows.insert(4, first)
	var last: Dictionary = rows.pop_at(1)
	last.dsq = true
	last.best = 65000
	rows.push_back(last)
	rows[0].best = 70000
	rows[1].best = 70000
	rows[0].at = 790000
	rows[1].at = 789000
	check(restored.restore(sample), "Penalty and disqualification order")
	var result: Dictionary = restored.results[0]
	check(result.player.dsq and not result.player.place and not result.player.points, "DSQ scored")
	check(
		result.rows[3].number == 4 and result.rows[3].points == 12, "Served twice or ignored order"
	)
	check(result.fastest == result.rows[1] and result.fastest.points == 19, "Fastest lap tie")
	check(result.winner == result.rows[0] and result.winner.points == 25, "Winner after penalty")
	for row in rows:
		row.best = 0
		row.lap = 0
		row.at = 0
	check(
		restored.restore(sample) and restored.results[0].fastest.is_empty(), "Missing fastest lap"
	)
	print(
		"2024 scoring fixture • 610 points • Leclerc 105 • McLaren 182 • Russell wins countback on 72"
	)


func tiebreaks():
	var entries := {}
	for n in [4, 16, 44, 63]:
		entries[n] = Standings.Standing.new(n, calendar.drivers[n].name, calendar.drivers[n])
		entries[n].add({"place": 11 if n != 4 else 12, "points": 0})
	entries[44].add({"place": 20, "points": 0})
	entries[16].add({"place": 20, "points": 0})
	var ranked := Standings.rank(entries)
	check(Standings.leaders(ranked).size() == 2, "Unbreakable tie should share rank")
	check(entries[16].rank == 1 and entries[44].rank == 1, "Name awarded the title")
	check(entries[63].rank == 3 and entries[4].rank == 4, "Skipped rank or P20 countback")
	entries[4].add({"place": 1, "points": 25})
	ranked = Standings.rank(entries)
	check(Standings.leaders(ranked).size() == 1 and ranked[0].key == 4, "Points must come first")


func invalid_records():
	var s := Championship.new(calendar, 0)
	for pair in [
		["year", 2025],
		["year", {}],
		["player", 99],
		["player", 1.5],
		["weather", -1],
		["rules", 3],
		["pace", 3],
		["distance", 4],
		["results", {}],
		["results", [null]],
		["calendar", [1]],
		["calendar", [{}, 2, 3, 4, 5, 6]]
	]:
		var data := fixture(1)
		data[pair[0]] = pair[1]
		check(not s.restore(data), "Accepted " + str(pair))
	for pair in [
		["number", 99],
		["number", 1],
		["laps", 11],
		["road", 0],
		["road", 2],
		["dsq", "false"],
		["time", -1],
		["at", 1200000],
		["best", 0],
		["lap", 11],
		["added", {}],
		["served", 2.5],
		["stops", 11]
	]:
		var data := fixture(1)
		data.results[0].rows[0][pair[0]] = pair[1]
		check(not s.restore(data), "Accepted result " + str(pair))
	var bad := fixture(1)
	bad.results.append(race(0))
	check(not s.restore(bad), "Duplicate event")
	bad.results[0].session = []
	check(not s.restore(bad), "Invalid session")
	bad = fixture(1)
	bad.results[0].rows.pop_back()
	check(not s.restore(bad), "Missing car")
	bad = fixture(1)
	bad.results[0].rows[0].road = 2
	bad.results[0].rows[1].road = 1
	check(not s.restore(bad), "Invented road order")
	bad = fixture(1)
	bad.results[0].rows[0].added = 10
	check(not s.restore(bad), "Unsettled penalty")
	bad = fixture(1)
	for row in bad.results[0].rows:
		row.laps = 9
	check(not s.restore(bad), "No car reached race distance")
	bad = fixture(6)
	bad.results.append(race(0))
	check(not s.restore(bad), "Extra race")


func write(file: String, text: String):
	var f := FileAccess.open(file, FileAccess.WRITE)
	f.store_string(text)
	f.close()


func saving():
	var profile := root_dir.path_join("viewer.cfg")
	if DirAccess.make_dir_absolute(root_dir) != OK:
		check(false, "Test directory unavailable")
		return
	write(profile, "Keep my controls")
	var store := Saves.new(profile)
	store.calendar = calendar
	check(
		store.latest() == -1 and not store.create(3, options) and not store.create(-1, options),
		"Slot bounds"
	)
	check(not store.create(0, {}), "Invalid options")
	check(store.create(0, options), "Save slot 1")
	var initial := store.slots[0]
	check(not store.create(0, options), "Silent overwrite")
	var other := Saves.new(profile)
	for i in [1, 2]:
		var draft := options.duplicate()
		draft.player = 4 if i == 1 else 43
		check(store.create(i, draft) and Saves.new(profile).latest() == i, "Latest slot")
	var updated := Championship.new(store.calendar, 0)
	check(updated.restore(fixture(1)) and store.publish(updated), "Publish first result")
	check(not store.plan(initial), "Stale plan")
	check(
		not other.create(0, options, true) and not other.create(1, options),
		"Stale writer replaced another save"
	)
	store = Saves.new(profile)
	check(store.latest() == 0 and store.slots[0].next == 1, "Resume last result")
	check(store.slots[1].player == 4 and store.slots[2].player == 43, "Mixed slots")
	var b := store.path(0, store.sides[0])
	var a := store.path(0, 1 - store.sides[0])
	var previous := FileAccess.get_file_as_string(a)
	var latest := FileAccess.get_file_as_string(b)
	write(b, latest.left(51))
	other = Saves.new(profile)
	check(other.slots[0].next == 0 and other.notices[0] != "", "Truncated latest not recovered")
	check(not store.create(0, options, true), "Stale overwrite of backup")
	write(a, '{"season":"wrong","checksum":"wrong"}')
	other = Saves.new(profile)
	check(
		not other.slots[0] and not other.create(0, options),
		"Both saves corrupt, slot not protected"
	)
	check(FileAccess.get_file_as_string(b) == latest.left(51), "Modified unreadable file")
	write(a, previous)
	var envelope: Dictionary = JSON.parse_string(latest)
	var data: Dictionary = JSON.parse_string(envelope.season)
	data.format = Saves.FORMAT + 1
	var text := JSON.stringify(data)
	write(b, JSON.stringify({"checksum": text.sha256_text(), "season": text}))
	other = Saves.new(profile)
	check(not other.slots[0] and not other.create(0, options, true), "Newer save rolled back")
	write(b, latest)
	other = Saves.new(profile)
	check(other.create(0, store.slots[1].options(), true), "Confirmed replacement")
	write(other.path(0, other.sides[0]), "")
	store = Saves.new(profile)
	check(
		store.slots[0].player == 4 and not store.slots[0].next,
		"Recovery revived a replaced campaign"
	)
	check(FileAccess.get_file_as_string(profile) == "Keep my controls", "Overwrote user profile")
	check(DirAccess.get_files_at(store.directory).size() == 6, "Temporary files left behind")
	for file in DirAccess.get_files_at(store.directory):
		DirAccess.remove_absolute(store.directory.path_join(file))
	DirAccess.remove_absolute(store.directory)
	DirAccess.remove_absolute(profile)
	DirAccess.remove_absolute(root_dir)
