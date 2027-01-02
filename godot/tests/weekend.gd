extends "campaign.gd"
## Deterministic game rules. The crossing fixtures inherited from G60
## describe synthetic finishes and never become the game's rival times.
const Weekend = Championship.Weekend
const Grid = Weekend.Grid
const Timing = Weekend.Timing
const CarSpec = Timing.CarSpec
const SPRINT_GRID := [1, 16, 11, 3, 55, 81, 18, 14, 4, 27, 63, 44, 31, 20, 22, 10, 24, 2, 77, 23]
const LENGTH := [1, 1, 3, 19]


func _initialize():
	decisions()
	timing()
	fields()
	performance_modes()
	performance_saves()
	round_trip()
	invalid_weekends()
	checkpoint()
	print("Weekend rules and saves • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))


func decisions():
	var order := range(1, 21)
	var drops := {
		1: [5],
		3: [3],
		18: [15],
		6: [16],
		7: [Grid.PIT],
		11: [Grid.DISQUALIFIED],
		20: [Grid.DISQUALIFIED]
	}
	var previous := order.duplicate()
	previous.reverse()
	var actual := Grid.allocate(order, drops, [16, 17], previous)
	check(
		actual == [2, 4, 5, 8, 1, 3, 9, 10, 12, 13, 14, 15, 19, 18, 6, 17, 16, 20, 11, 7],
		"Grid collision, back, 107%, DSQ and pit queue"
	)
	check(order == range(1, 21), "Grid mutated input")
	check(Grid.allocate(order, {20: [3]}, [], order) == order, "Unoccupied penalty positions")
	var tie := {5: 92000, 1: 92000, 7: 0, 2: 0}
	check(Timing.order([1, 5, 2, 7], tie, 5, 94000) == [5, 1, 2, 7], "Earlier lap lost tie")
	check(Timing.order([5, 1, 2, 7], tie, 5, 150000) == [1, 5, 2, 7], "Late lap won tie")
	check(Timing.order([5, 1, 2, 7], tie, 2, 0, false) == [5, 1, 7, 2], "Did not leave garage")
	check(Timing.order([5, 1, 2, 7], tie, 2, 0, true) == [5, 1, 2, 7], "Deleted attempt order")
	# Verified 2024 sporting decisions and unchanged qualifying order.
	for i in 6:
		var w := meeting(i)
		var q: Dictionary = w.clock.source.qualifying
		var rules := Grid.decisions(int(q.session), w.clock.seats)
		var practice := "FP1" if not i else "FP3"
		var players := w.field.drivers.keys()
		var times := w.clock.targets(practice, players)
		var fp := Timing.order(players, times, 0, 0)
		check(
			Grid.allocate(w.clock.convert(q.order), rules, [], fp) == w.clock.convert(q.grid),
			"Event GP grid " + str(i)
		)
		if i == 0:
			check(
				(
					Grid.allocate(
						w.clock.convert(w.clock.source.shootout.order),
						Grid.decisions(9502, w.clock.seats),
						[],
						fp
					)
					== SPRINT_GRID
				),
				"Miami Sprint grid"
			)
	# The season substitute inherits the grid ruling of the occupied seat.
	for test in [
		[5, 2, Grid.PIT],
		[0, 30, 3],
		[1, 50, Grid.DISQUALIFIED],
		[3, 44, Grid.PIT],
		[3, 31, Grid.PIT],
		[3, 24, Grid.BACK],
		[5, 77, 5]
	]:
		var w := meeting(test[0], test[1])
		var decisions_for_grid := Grid.decisions(
			int(w.clock.source.qualifying.session), w.clock.seats
		)
		check(decisions_for_grid[w.player][0] == test[2], "Driver substitution " + str(test))


func meeting(i: int, player := 16, dist := 2, level := 0) -> Weekend:
	return Weekend.new(calendar.lineup(i, player), player, dist, level, 1, 0)


func attempt(stage: String, ms: int, approach := 2000) -> Dictionary:
	return {
		"stage": stage,
		"kind": "run",
		"elapsed": ms + approach,
		"splits": [31000, 64000, ms],
		"cause": 0,
		"flying": true
	}


func go(w: Weekend, kind: String):
	check(w.accept({"stage": w.stage, "kind": kind}), "Advance " + w.stage + " / " + kind)


func timing():
	var w := meeting(2)
	check(w.stage == "FP1" and w.remaining == 3600000 and w.timed and w.practice, "Practice clock")
	var run := attempt("FP1", 101250)
	check(w.accept(run), "First attempt")
	run.splits[2] = 5
	check(w.current.best[2] == 101250 and w.log[0].splits[2] == 101250, "Mutable lap reference")
	check(
		w.accept(attempt("FP1", 103000)) and w.current.best[2] == 101250, "Slower lap replaced best"
	)
	check(w.accept(attempt("FP1", 99999)) and w.current.best_run == 3, "Faster run")
	check(w.accept(attempt("FP1", 99999)) and w.current.best_run == 3, "Tie lost first setter")
	var deleted := {
		"kind": "run", "stage": "FP1", "elapsed": 112400, "splits": [], "flying": true, "cause": 1
	}
	check(
		w.accept(deleted) and w.current.best[2] == 99999 and w.current.valid == 4,
		"Invalid lap overrode best"
	)
	check(
		(
			w.current.runs == 5
			and w.remaining == 3600000 - (101250 + 103000 + 99999 * 2 + 8000 + 112400)
		),
		"Time used"
	)
	go(w, "end")
	check(
		w.stage == "FP2" and not w.current.runs and not w.current.best, "Carry-over from practice"
	)
	go(w, "skip")
	check(w.stage == "Q1" and w.remaining == 1080000 and w.current.cut == 15, "Q1 clock")
	check(w.accept(attempt("Q1", w.current.target - 1)) and w.current.position <= 15, "Q1 cut")
	check(not w.accept({"kind": "grid", "stage": "Q1"}), "Bypassed attempted Q1")
	go(w, "end")
	check(
		w.stage == "Q2" and w.remaining == 900000 and w.current.cut == 10 and not w.current.best,
		"Q2 reset"
	)
	check(w.accept(attempt("Q2", w.current.target + 1)) and w.current.position > 10, "Q2 cut")
	go(w, "end")
	check(
		w.stage == "GP" and w.reports.Q3.auto and w.grids.GP.qualifying.find(16) >= 10,
		"Re-entered Q3"
	)
	check(w.grid_for_race().drivers[16].slot == w.reports.Q2.position, "Q2 elimination place")
	w = meeting(2)
	go(w, "skip")
	check(w.accept(attempt("Q1", 119000)), "Long Q1 lap")
	go(w, "end")
	check(
		w.grids.GP.unclassified == [16] and w.grid_for_race().drivers[16].slot == 20,
		"107% permission"
	)
	w = meeting(1, 27)
	go(w, "skip")
	for phase in ["Q1", "Q2", "Q3"]:
		check(w.stage == phase and w.accept(attempt(phase, 90000)), phase + " advancement")
		go(w, "end")
	check(
		w.grids.GP.qualifying[0] == 27 and w.grid_for_race().drivers[27].slot >= 19,
		"Technical DSQ despite pole"
	)
	w = meeting(0, 77)
	go(w, "skip")
	for i in 3:
		check(w.remaining == [720000, 600000, 480000][i], "Sprint minutes")
		check(Timing.compound(w.stage) == ["MEDIUM", "MEDIUM", "SOFT"][i], "SQ tyre")
		check(w.accept(attempt(w.stage, 113000)), "Fast sprint time")
		go(w, "end")
	check(
		w.grids.Sprint.qualifying[0] == 77 and w.grid_for_race().drivers[77].slot == 4,
		"Three-place penalty"
	)
	check(w.grid_for_race().drivers[23].box.has("pitIndex"), "Albon pit start")
	w = meeting(1)
	go(w, "skip")
	go(w, "end")
	check(w.stage == "GP" and w.reports.Q2.auto and w.reports.Q3.auto, "No time eliminated")
	check(not w.accept({"stage": "GP", "kind": "end"}), "Skipped Grand Prix")
	w = meeting(0)
	go(w, "skip")
	go(w, "grid")
	check(
		w.stage == "Sprint" and w.reports.SQ1.order[0] == 4 and w.reports.SQ3.order[0] == 1,
		"One order reused across shootout"
	)
	check(not w.accept({"stage": "Sprint", "kind": "skip"}), "Skipped Sprint")


func fields():
	for i in 6:
		var base := calendar.events[i]
		var before := JSON.stringify(base.grid)
		for driver in calendar.numbers:
			for dist in 4:
				var w := meeting(i, driver, dist, dist % 3)
				check(
					(
						w.schedule
						== (
							["FP1", "SQ1", "SQ2", "SQ3", "Sprint", "Q1", "Q2", "Q3", "GP"]
							if not i
							else ["FP1", "FP2", "FP3", "Q1", "Q2", "Q3", "GP"]
						)
					),
					"Schedule"
				)
				check(w.grand_laps == [1, 3, 10, base.full_laps][dist], "GP distance")
				check(w.sprint_laps == (0 if i else LENGTH[dist]), "Sprint distance")
				check(w.clock.seats.values().size() == 20 and w.player in w.field.drivers, "Driver")
				for key in w.schedule:
					if not Timing.MINUTES.has(key):
						continue
					var group := w.field.drivers.keys()
					var targets := w.clock.targets(key, group)
					check(targets.size() == 20, key + " opponents")
					for n in group:
						check(targets[n] >= 0 and targets[n] < 200000, key + " timing")
				go(w, "skip")
				go(w, "grid")
				var expected: Array = (
					w.clock.convert(SPRINT_GRID)
					if not i
					else w.clock.convert(w.clock.source.qualifying.grid)
				)
				check(w.grids[w.stage].order == expected, "2024 grid")
				var roster := w.grid_for_race()
				check(
					roster != w.field and roster.drivers.size() == 20 and roster.grid.size() == 20,
					"Private grid"
				)
				for j in 20:
					var n: int = expected[j]
					var spec: Dictionary = roster.drivers[n]
					var original: Dictionary = w.field.drivers[n]
					check(spec.slot == j + 1 and roster.grid[j] == spec, "Slot")
					check(
						(
							spec.chassis == original.chassis
							and original.code == spec.code
							and spec.strategy == original.strategy
						),
						"Changed car"
					)
					check(
						(
							roster.team(n) == w.field.team(n)
							and roster.teammate(n).number == w.field.teammate(n).number
						),
						"Lost team"
					)
					check(
						(
							spec.box.has("pitIndex")
							== ((n == 23) if i == 0 else original.box.has("pitIndex"))
						),
						"Wrong pit queue"
					)
				var copy := meeting(i, driver, dist, dist % 3)
				check(
					(
						copy.restore(JSON.parse_string(JSON.stringify(w.log)))
						and copy.grids == w.grids
					),
					"Loaded grid differs"
				)
		check(JSON.stringify(base.grid) == before, "Mutated event roster")


func performance_modes():
	for i in calendar.sessions.size():
		var field := calendar.events[i]
		for code in ["Q1", "Q2", "Q3", "SQ1", "SQ2", "SQ3", "FP1"]:
			if i and code.begins_with("S"):
				continue
			var numbers := field.drivers.keys()
			var teams := Timing.new(field, 16, 2, CarSpec.Mode.TEAMS)
			var raw := teams.targets(code, numbers)
			var lowest := float(teams.times(code).values().filter(func(ms): return ms > 0).min())
			var equal := Timing.new(field, 16, 2, CarSpec.Mode.EQUAL)
			var times := equal.targets(code, numbers)
			var different := false
			for n in numbers:
				var ms := teams.recorded_ms(code, n)
				if ms:
					check(raw[n] == ms, "Changed recorded GP target")
					different = different or raw[n] != times[n]
				if raw[n]:
					check(absf(times[n] / lowest - 1.) < .012, "Chassis advantage in equal GP")
				else:
					check(not times[n], "Lost no-time in equal GP")
			check(different, "Equal cars kept team times")
		for mode in CarSpec.CHOICES:
			var w := Weekend.new(field, 16, 2, 0, 1, 0, mode)
			go(w, "skip")
			go(w, "grid")
			var grid: Array = w.grids[w.stage].order
			var recorded: Array = (
				SPRINT_GRID if i == 0 else field.grid.map(func(d): return int(d.number))
			)
			check(grid == recorded, "Performance changed event grid")
			var plan := Saves.SingleRace.new(field)
			plan.enter_weekend(w)
			check(plan.performance == mode, "Lost performance in grid plan")
	# A driver who originally missed Q2 may get through both rounds.
	var monza := calendar.events[2]
	var clock := Timing.new(monza, 16, 0)
	var n := int(clock.source.qualifying.order[-1])
	check(clock.recorded_ms("Q1", n) > 0 and not clock.recorded_ms("Q2", n), "Promotion fixture")
	check(clock.targets("Q3", [n])[n] > 0, "Promoted twice without a Q3 target")
	clock.performance = CarSpec.Mode.LEGACY
	check(not clock.targets("Q3", [n])[n], "Changed old knockout results")
	var singapore := Timing.new(calendar.events[4], 1, 0)
	check(not singapore.targets("Q3", [16])[16], "Invented a time after a deleted lap")


func performance_saves():
	var store := Saves.new()
	for weekends in [false, true]:
		var data := season_log(1) if weekends else fixture(1)
		data.slot = 0
		data.revision = 9
		data.format = 3
		for mode in CarSpec.CHOICES:
			data.performance = mode
			var loaded := store.restore(JSON.parse_string(JSON.stringify(data)), 0)
			check(loaded and loaded.performance == mode, "Lost performance")
			if not loaded:
				continue
			check(loaded.serialize().performance == mode, "Performance round trip")
			store.slots[0] = loaded
			check(store.plan(loaded).performance == mode, "Lost saved car settings")
			if weekends:
				check(loaded.current.clock.performance == mode, "Wrong timing on resume")
		for bad in [-1, 2, 3, .5, true, "0", null]:
			data.performance = bad
			check(not store.restore(data, 0), "Invalid performance " + str(bad))
		data.erase("performance")
		check(not store.restore(data, 0), "Missing performance in new save")
		data.format = 2 if weekends else 1
		var legacy := store.restore(data, 0)
		check(legacy and legacy.performance == CarSpec.Mode.LEGACY, "Old season handling")
		if legacy:
			check(not legacy.serialize().has("performance"), "Rewrote old format")
			store.slots[0] = legacy
			check(
				store.plan(legacy).performance == CarSpec.Mode.LEGACY, "Lost old handling on grid"
			)
		data.performance = CarSpec.Mode.TEAMS
		check(not store.restore(data, 0), "Unexpected performance in old format")
	var options := Championship.new(calendar, 1).options()
	options.erase("performance")
	check(
		store.create(1, options) and store.slots[1].performance == CarSpec.Mode.TEAMS,
		"New season defaults"
	)


func sprint_fact() -> Dictionary:
	var final := race(0)
	final.session = 9506
	for i in final.rows.size():
		var row: Dictionary = final.rows[i]
		row.laps = 3
		row.lap = 2
		row.time = 310000 + 1000 * i
		row.at = 200000 + 1000 * i
		row.stops = 0
	return {"stage": "Sprint", "kind": "sprint", "finish": final}


func season_log(count: int) -> Dictionary:
	var data := fixture(count)
	data.weekends = true
	data.meetings = []
	for i in mini(6, count + 1):
		var log := [{"stage": "FP1", "kind": "skip"}]
		if not i:
			log.append({"stage": "SQ1", "kind": "grid"})
			log.append(sprint_fact())
		if i < count:
			log.append({"stage": "Q1", "kind": "grid"})
		data.meetings.append(log)
	return data


func round_trip():
	for count in 7:
		var data := season_log(count)
		var s := Championship.new(calendar, 0)
		check(s.restore(data), "Season " + str(count))
		if not s.meetings:
			return
		check(s.scored and s.next == count, "Lost provisional score")
		check(s.current == null if count == 6 else s.current.stage == "Q1", "Incorrect round")
		var sprint: Dictionary = s.meetings[0].sprint
		check(sprint.fastest.number == 81 and not sprint.fastest.bonus, "Sprint fastest bonus")
		for i in 20:
			check(sprint.rows[i].points == maxi(0, 8 - i), "Sprint award")
		check(s.table.drivers[16].starts == count, "Sprint counted as GP")
		if not count:
			check(
				s.table.drivers[4].points == 8 and not s.table.drivers[4].wins,
				"Sprint victory counted as a GP"
			)
			check(
				s.table.teams["McLaren"].points == 8 and not s.table.teams["McLaren"].podiums,
				"Team points"
			)
		if count == 6:
			check(
				s.table.drivers[16].points == 111 and s.table.teams.Ferrari.points == 173,
				"Final tally"
			)
		var copy := s.serialize()
		check(
			not copy.meetings[0][2].finish.rows[0].has("points") and not copy.has("table"),
			"Stored computed points"
		)
		copy.meetings[0][2].finish.rows[0].points = 999
		var other := Championship.new(calendar, 0)
		check(other.restore(JSON.parse_string(JSON.stringify(copy))), "Restore race facts")
		check(other.table.drivers[4].points == s.table.drivers[4].points, "Trusted derived score")
		check(other.meetings[0].sprint.rows == sprint.rows, "Duplicate score")
		for i in count:
			check(
				not other.meetings[i].stage and other.meetings[i].race == other.results[i],
				"Incomplete archive"
			)


func invalid_weekends():
	var s := Championship.new(calendar, 0)
	for broken in [
		true,
		"",
		{},
		null,
		[null],
		[],
		[[{"stage": 22, "kind": "end"}]],
		[[{"stage": "FP1", "kind": {}}]],
		[[{"stage": "Q1", "kind": "end"}]],
		[[{"stage": "FP1", "kind": "grid"}]]
	]:
		var data := fixture(0)
		data.weekends = true
		data.meetings = broken
		check(not s.restore(data), "Accepted invalid session data")
	for field in [
		"rows",
		"session",
		"points",
		"order",
		"driver",
		"laps",
		"dsq",
		"time",
		"repeated",
		"missing",
		"round",
		"format",
		"count"
	]:
		var data := season_log(1)
		var fact: Dictionary = data.meetings[0][2]
		match field:
			"rows":
				fact.finish.rows.pop_back()
			"session":
				fact.finish.session = 9507
			"points":
				fact.finish.erase("rows")
			"order":
				fact.finish.rows.reverse()
			"driver":
				fact.finish.rows[1].number = 43
			"laps":
				fact.finish.rows[0].laps = 10
			"dsq":
				fact.finish.rows[19].dsq = true
			"time":
				fact.finish.rows[3].time = 1
			"repeated":
				data.meetings[0].insert(3, fact.duplicate(true))
			"missing":
				data.meetings[0].remove_at(2)
			"round":
				data.meetings[0].pop_back()
			"format":
				data.weekends = false
			"count":
				data.meetings.pop_back()
		check(not s.restore(data), "Invalid Sprint " + field)
	var w := meeting(2)
	var phase := w.stage
	for change in [
		{"elapsed": 0},
		{"elapsed": 99999999},
		{"elapsed": 100},
		{"elapsed": 1.5},
		{"cause": 5},
		{"cause": 50},
		{"flying": null},
		{"flying": false},
		{"splits": [1, 2]},
		{"splits": [1, 2, 2]},
		{"splits": [1, -1, 4]},
		{"splits": [1, 2.1, 7]},
		{"splits": [1, 2, 999999]}
	]:
		var action := attempt(phase, 100000)
		action.merge(change, true)
		check(
			not w.accept(action) and not w.log and not w.current.runs,
			"Invalid attempt " + str(change)
		)
	var late := attempt(phase, 100000, w.remaining)
	check(not w.accept(late), "Started at the flag")
	var final := attempt(phase, 100000, w.remaining - 1)
	check(w.accept(final) and not w.remaining and not w.can_run, "Started before flag")


# Even repeated short, abandoned attempts must leave enough room for
# every legal run, the Sprint and all six race classifications on disk.
func full_archive(store: Saves):
	var data := season_log(6)
	var attempts := 0
	for i in data.meetings.size():
		var actions: Array = []
		for stage in Weekend.SHORT if i == 0 else Weekend.NORMAL:
			if stage == "GP":
				break
			if stage == "Sprint":
				actions.append(sprint_fact())
				continue
			var stop := {
				"stage": stage,
				"kind": "run",
				"elapsed": 1000,
				"flying": false,
				"splits": [],
				"cause": Weekend.Cause.ABANDONED
			}
			for n in Weekend.MAX_RUNS - 1:
				actions.append(stop)
			actions.append(attempt(stage, 90000))
			actions.append({"stage": stage, "kind": "end"})
			attempts += Weekend.MAX_RUNS
		data.meetings[i] = actions
	var s := Championship.new(calendar, 2)
	check(s.restore(data) and store.publish(s), "Maximum session archive")
	var saved: Championship = store.scan(2).season
	check(saved and saved.finished, "Failed to decode maximum archive")
	if not saved:
		return
	var recovered := 0
	for event in saved.meetings:
		for sheet in event.reports.values():
			recovered += sheet.attempts.size()
			check(sheet.best_run == Weekend.MAX_RUNS and sheet.valid == 1, "Lost final attempt")
	check(recovered == attempts and attempts == 37 * Weekend.MAX_RUNS, "Missing session")
	data.meetings[0].insert(Weekend.MAX_RUNS, attempt("FP1", 89000))
	check(not s.restore(data), "Accepted too many practice attempts")


func checkpoint():
	var profile := root_dir.path_join("viewer.cfg")
	var store := Saves.new(profile)
	store.calendar = calendar
	var setup := options.duplicate()
	setup.weekends = true
	check(store.create(0, setup) and store.create(1, options), "GP and weekend saves coexist")
	check(
		(
			store.decode(store.path(0, 0)).format == Saves.SIX_ROUND_FORMAT
			and store.decode(store.path(1, 0)).format == Saves.SIX_ROUND_FORMAT
		),
		"Version mismatch"
	)
	var stale := Saves.new(profile)
	var opening := store.slots[0]
	check(store.progress(opening, 0, attempt("FP1", 115500)), "Save lap")
	check(not store.progress(opening, 0, attempt("FP1", 115000)), "Repeated save")
	check(not stale.progress(stale.slots[0], 0, attempt("FP1", 114500)), "Stale writer")
	check(not store.progress(store.slots[0], 1, attempt("FP1", 114500)), "Wrong round")
	check(store.progress(store.slots[0], 0, {"stage": "FP1", "kind": "skip"}), "Skip practice")
	write(store.path(0, store.sides[0]), "truncated")
	store = Saves.new(profile)
	var w := store.slots[0].current
	check(
		store.notices[0] and w.stage == "FP1" and w.current.best[2] == 115500,
		"Failed to recover latest lap"
	)
	check(not store.slots[1].weekends and not store.notices[1], "Changed older slot")
	for action in [
		{"stage": "FP1", "kind": "end"}, {"stage": "SQ1", "kind": "grid"}, sprint_fact()
	]:
		check(store.progress(store.slots[0], 0, action), "Resume after damage")
	store = Saves.new(profile)
	check(
		store.slots[0].current.stage == "Q1" and store.slots[0].table.drivers[4].points == 8,
		"Sprint checkpoint"
	)
	check(not store.progress(store.slots[0], 0, sprint_fact()), "Re-awarded Sprint")
	check(
		store.create(0, options, true) and not Saves.new(profile).slots[0].weekends,
		"Replace weekend with GP season"
	)
	full_archive(store)
	for name in DirAccess.get_files_at(store.directory):
		DirAccess.remove_absolute(store.directory.path_join(name))
	DirAccess.remove_absolute(store.directory)
	DirAccess.remove_absolute(root_dir)
