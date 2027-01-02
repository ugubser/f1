extends SceneTree
## Score independently published results using the same save loader and
## weekend logic as Drive. This fixture is for tests only. Times below
## are synthetic. Scoring places and fastest drivers come from OpenF1.
const Saves = preload("res://drive/campaign/saves.gd")
const Calendar = Saves.Calendar
const Season = Saves.Championship
const Weekend = Season.Weekend
const Grid = Weekend.Grid
const GRANDS_PRIX := {
	9472: [1, 11, 55, 16, 63, 4, 44, 81, 14, 18],
	9480: [1, 11, 16, 81, 14, 63, 38, 4, 44, 27],
	9488: [55, 16, 4, 81, 11, 18, 22, 14, 27, 20],
	9496: [1, 11, 55, 16, 4, 14, 63, 81, 44, 22],
	9673: [1, 4, 11, 16, 55, 63, 14, 81, 44, 27],
	9507: [4, 1, 16, 11, 55, 44, 22, 63, 14, 31],
	9515: [1, 4, 16, 81, 55, 44, 63, 11, 18, 22],
	9523: [16, 81, 55, 4, 63, 1, 44, 22, 23, 10],
	9531: [1, 4, 63, 44, 81, 14, 18, 3, 10, 31],
	9539: [1, 4, 44, 63, 16, 55, 81, 11, 10, 31],
	9550: [63, 81, 55, 44, 1, 27, 11, 20, 3, 10],
	9558: [44, 1, 4, 81, 55, 27, 18, 14, 23, 22],
	9566: [81, 4, 44, 16, 1, 55, 11, 63, 22, 18],
	9574: [44, 81, 16, 1, 4, 55, 11, 14, 31, 3],
	9582: [4, 1, 16, 81, 55, 11, 63, 44, 10, 14],
	9590: [16, 81, 4, 55, 44, 1, 63, 11, 23, 20],
	9598: [81, 16, 63, 4, 1, 14, 23, 43, 44, 50],
	9606: [4, 1, 81, 63, 16, 44, 55, 14, 27, 11],
	9617: [16, 55, 1, 4, 81, 63, 11, 27, 30, 43],
	9625: [55, 4, 16, 44, 63, 1, 20, 81, 27, 10],
	9636: [1, 31, 10, 63, 16, 4, 22, 81, 30, 44],
	9644: [63, 44, 55, 16, 1, 4, 81, 27, 22, 11],
	9655: [1, 16, 81, 63, 10, 55, 14, 24, 20, 4],
	9662: [4, 55, 16, 44, 63, 1, 10, 27, 14, 81],
}
const FASTEST := [
	1, 16, 16, 1, 14, 81, 63, 44, 44, 4, 14, 55, 63, 11, 4, 4, 4, 3, 31, 16, 1, 4, 4, 20
]
const SPRINTS := {
	9672: [1, 44, 11, 16, 55, 4, 81, 63],
	9506: [1, 16, 11, 3, 55, 81, 27, 22],
	9549: [1, 81, 4, 63, 55, 44, 16, 11],
	9616: [1, 55, 4, 16, 63, 44, 20, 27],
	9635: [4, 81, 16, 1, 55, 63, 10, 11],
	9654: [81, 4, 63, 55, 16, 44, 27, 1],
}
# https://www.formula1.com/en/results/2024/drivers
const POINTS := {
	"VER": 437,
	"NOR": 374,
	"LEC": 356,
	"PIA": 292,
	"SAI": 290,
	"RUS": 245,
	"HAM": 223,
	"PER": 152,
	"ALO": 70,
	"GAS": 42,
	"HUL": 41,
	"TSU": 30,
	"STR": 24,
	"OCO": 23,
	"MAG": 16,
	"ALB": 12,
	"RIC": 12,
	"BEA": 7,
	"COL": 5,
	"ZHO": 4,
	"LAW": 4,
	"BOT": 0,
	"SAR": 0,
	"DOO": 0
}
# https://www.formula1.com/en/results/2024/team
const TEAMS := {
	"McLaren": 666,
	"Ferrari": 652,
	"Red Bull Racing": 589,
	"Mercedes": 468,
	"Aston Martin": 94,
	"Alpine": 65,
	"Haas F1 Team": 58,
	"RB": 46,
	"Williams": 17,
	"Kick Sauber": 4
}
var calendar := Calendar.new()
var checks := 0
var failures := 0


func check(ok: bool, label: String):
	checks += 1
	if not ok:
		failures += 1
		if failures <= 20:
			push_error(label)


func _initialize():
	check(calendar.sessions == GRANDS_PRIX.keys(), "Calendar order")
	check(calendar.numbers.size() == 25, "Season seats")
	check(
		(
			calendar.date(0) == "2 Mar"
			and calendar.date(21) == "23 Nov"
			and calendar.date(23) == "8 Dec"
		),
		"Local dates"
	)
	verify_scoring()
	verify_grids()
	verify_saves()
	verify_archive()
	print("2024 calendar • %d checks • %d failures" % [checks, failures])
	quit(int(failures != 0))


func finish(i: int, sprint := false) -> Dictionary:
	var field := calendar.events[i]
	var id: int = Calendar.schedule[field.id].sprint if sprint else field.id
	var order: Array = (SPRINTS[id] if sprint else GRANDS_PRIX[id]).duplicate()
	for n in field.drivers:
		if n not in order:
			order.append(n)
	var rows := []
	for j in order.size():
		var n: int = order[j]
		rows.append(
			{
				"number": n,
				"laps": 1,
				"time": 100000 + j * 1000,
				"road": j + 1,
				"dsq": false,
				"added": 0,
				"served": 0,
				"best": 87000 if n == FASTEST[i] else 89000 + j,
				"lap": 1,
				"at": 100000 + j * 1000,
				"stops": 0
			}
		)
	return {"session": id, "rows": rows}


func fixture() -> Dictionary:
	var season := Season.new(calendar, 0)
	season.distance = 0
	season.weekends = true
	var data := season.serialize()
	for i in calendar.sessions.size():
		var log := [{"stage": "FP1", "kind": "skip"}]
		if calendar.has_sprint(i):
			log.append({"stage": "SQ1", "kind": "grid"})
			log.append({"stage": "Sprint", "kind": "sprint", "finish": finish(i, true)})
		log.append({"stage": "Q1", "kind": "grid"})
		data.meetings.append(log)
		data.results.append(finish(i))
	return data


func verify_scoring():
	var data := fixture()
	var season := Season.new(calendar, 0)
	check(season.restore(JSON.parse_string(JSON.stringify(data))), "Restore all 30 classifications")
	if not season.finished:
		check(false, "Season did not finish")
		return
	var table := season.table
	check(
		table.teams.size() == TEAMS.size() and table.driver_order.size() == POINTS.size(),
		"Number of entries"
	)
	for code in POINTS:
		check(table.people[code].points == POINTS[code], "Driver points " + code)
	for team in TEAMS:
		check(table.teams[team].points == TEAMS[team], "Team points " + team)
	check(
		table.drivers[38] == table.drivers[50] and table.people.BEA.starts == 3,
		"Two Bearman titles"
	)
	check(
		"BEA" in table.teams.Ferrari.members and "BEA" in table.teams["Haas F1 Team"].members,
		"Reserve constructor entries"
	)
	check(table.driver_order[0].key == 1 and table.team_order[0].name == "McLaren", "Winners")
	check(table.people.ALB.rank == 16 and table.people.RIC.rank == 17, "GP countback")
	check(table.people.ZHO.rank == 20 and table.people.LAW.rank == 21, "Sprint countback")
	print(
		(
			"2024 fixtures • %d drivers • %d teams • VER %d • McLaren %d"
			% [
				table.driver_order.size(),
				table.teams.size(),
				table.people.VER.points,
				table.teams.McLaren.points
			]
		)
	)
	data.meetings[4][2].finish.session = 9506
	check(not season.restore(data), "Miami Sprint accepted at Shanghai")


func verify_grids():
	var total := 0
	for i in calendar.sessions.size():
		var original := calendar.events[i]
		var id := original.id
		var label := calendar.circuit(i)
		var record: Dictionary = Calendar.schedule[id]
		var expected := original.grid.duplicate(true)
		var count := 19 if id == 9488 else 20
		check(original.grid.size() == count, label + " field")
		total += count
		for n in calendar.numbers:
			var field := calendar.lineup(i, n)
			var who: Dictionary = calendar.drivers[n]
			check(field.number_for(who.code) == n and field.team(n) == who.team, label + " player")
			check(field.drivers.size() == count and field.grid.size() == count, label + " seats")
			var w := Weekend.new(field, n, 3, 0, 1, 0)
			var book := w.clock.source
			check(book.qualifying.session == record.qualifying, label + " qualifying session")
			check(
				w.schedule == (Weekend.SHORT if calendar.has_sprint(i) else Weekend.NORMAL),
				label + " weekend format"
			)
			check(w.clock.seats.size() == count, label + " seat mapping")
			for j in count:
				var seat: Dictionary = field.grid[j]
				var ref: Dictionary = expected[j]
				check(
					(
						seat.box == ref.box
						and seat.chassis == ref.chassis
						and seat.strategy == ref.strategy
					),
					label + " original car"
				)
				check(
					(
						seat.number == field.number_for(seat.code)
						and seat.number == w.clock.seats[int(ref.number)]
					),
					label + " unique driver"
				)
			var other := field.teammate(n)
			if id == 9488 and n in [2, 23, 43]:
				check(not other and field.teammate_label(n) == "Single entry", "Melbourne Williams")
			else:
				check(other and other.chassis == field.drivers[n].chassis, label + " teammate")
			for j in book.practice.size():
				var code := "FP%d" % (j + 1)
				check(book.practice[j].session == record.practice[j], label + " " + code)
				var times := w.clock.targets(code, field.drivers.keys())
				check(times.size() == count, label + " practice field")
				for driver in times:
					check(
						(times[driver] == 0) == (w.clock.recorded_ms(code, driver) == 0),
						label + " missing practice time"
					)
			for key in ["qualifying", "shootout"]:
				if not book.has(key):
					continue
				var q: Dictionary = book[key]
				var order := w.clock.convert(q.grid)
				var rules := Grid.decisions(q.session, w.clock.seats)
				if n == 16:
					var quali := w.clock.convert(q.order)
					var fp := "FP1" if calendar.has_sprint(i) else "FP3"
					var practice := field.drivers.keys()
					practice.sort_custom(
						func(a, b):
							var ta := w.clock.recorded_ms(fp, a)
							var tb := w.clock.recorded_ms(fp, b)
							return ta > 0 and (not tb or ta < tb)
					)
					var unclassified := quali.filter(
						func(driver): return q.times[0].get(str(driver), 0) == 0
					)
					var calculated := Grid.allocate(quali, rules, unclassified, practice)
					check(
						calculated == order,
						label + " " + key + " " + str(calculated) + " vs " + str(order)
					)
				var grid := Grid.assemble(field, order, w.sprint_laps if key == "shootout" else 0)
				if key == "shootout":
					check(
						book.sprint == record.sprint and book.shootout.session == record.shootout,
						label + " Sprint"
					)
				for driver in order:
					var queued: bool = grid.drivers[driver].box.has("pitIndex")
					check(
						queued == (rules.get(driver, [0])[0] == Grid.PIT),
						"%s %s #%d pit start" % [label, key, driver]
					)
			check(w.accept({"stage": "FP1", "kind": "skip"}), label + " practice skip")
			while w.timed:
				check(w.accept({"stage": w.stage, "kind": "end"}), label + " elimination")
			check(w.grid_for_race().drivers.size() == count, label + " local grid")
		check(original.grid == expected, label + " modified published lineup")
	check(total == 479, "2024 starting entries")


func verify_saves():
	var store := Saves.new()
	var data := fixture()
	data.format = Saves.FORMAT
	data.revision = 1
	data.slot = 0
	var valid := store.restore(data, 0)
	check(valid and valid.finished, "Complete 24-round archive")
	data.format = Saves.SIX_ROUND_FORMAT
	check(not store.restore(data, 0), "Downgraded full season")
	data.format = Saves.FORMAT
	data.calendar[0] = data.calendar[1]
	check(not store.restore(data, 0), "Reordered calendar")
	data.calendar[0] = 9472
	data.erase("performance")
	check(not store.restore(data, 0), "Missing performance")
	for format in range(1, 4):
		var short_season := Season.new(Calendar.new(true), 1)
		short_season.performance = (
			Season.CarSpec.Mode.LEGACY if format < 3 else Season.CarSpec.Mode.EQUAL
		)
		var prior := short_season.serialize()
		prior.format = format
		prior.slot = 1
		prior.revision = 1
		if format != 1:
			prior.weekends = true
			prior.meetings = [[]]
		var saved := store.restore(prior, 1)
		check(saved and saved.calendar.sessions == Calendar.SHORT, "Older format %d" % format)
		store.slots[1] = saved
		check(store.plan(saved).roster.id == 9507, "Changed older starting grid")
		if format != 1:
			check(
				store.progress(saved, 0, {"kind": "skip", "stage": "FP1"}), "Old weekend checkpoint"
			)
			saved = store.slots[1]
			check(saved.current.stage == "SQ1", "Miami stage lost")
		check(Saves.format_for(saved.serialize()) == format, "Rewrote original save format")
		check(
			store.create(2, valid.options(), true) and store.plan(store.slots[2]).roster.id == 9472,
			"New slot inherited legacy schedule"
		)


# The largest allowed weekend log includes 150 timed sessions. Save
# attempts for every one, including the last Q3, then reopen from disk.
func verify_archive():
	var data := fixture()
	var attempts := 0
	for i in calendar.sessions.size():
		var sprint := calendar.has_sprint(i)
		var log := []
		for stage in Weekend.SHORT if sprint else Weekend.NORMAL:
			if stage == "GP":
				break
			if stage == "Sprint":
				log.append(data.meetings[i][2])
				continue
			for j in Weekend.MAX_RUNS:
				var valid := j + 1 == Weekend.MAX_RUNS
				log.append(
					{
						"kind": "run",
						"stage": stage,
						"elapsed": 68000 if valid else 1000,
						"cause": 0 if valid else Weekend.Cause.ABANDONED,
						"flying": valid,
						"splits": [21000, 46000, 68000] if valid else []
					}
				)
				attempts += 1
			log.append({"stage": stage, "kind": "end"})
		data.meetings[i] = log
	var profile := "user://calendar-archive-%d.cfg" % OS.get_process_id()
	var store := Saves.new(profile)
	var full := Season.new(calendar, 0)
	check(full.restore(data), "Maximum valid season")
	if not full.finished or not store.publish(full):
		check(false, "Maximum season failed to write " + store.message)
		return
	var old := Season.new(Calendar.new(true), 1)
	old.weekends = true
	var original := old.serialize()
	original.meetings = [[]]
	check(old.restore(original) and store.publish(old), "Save six and 24 together")
	var size := FileAccess.open(store.path(0, store.sides[0]), FileAccess.READ).get_length()
	store = Saves.new(profile)
	var restored := store.slots[0]
	check(restored and restored.finished and restored.meetings.size() == 24, "Lost finale")
	if restored:
		var kept := 0
		for weekend in restored.meetings:
			for session in weekend.reports.values():
				kept += session.attempts.size()
				check(session.best_run == Weekend.MAX_RUNS, "Lost last lap")
		check(kept == attempts and kept == 150 * Weekend.MAX_RUNS, "Attempt count")
		check(restored.table.people.BEA.points == 7, "Reloaded scores")
		print("Archive • %d attempts • %d bytes" % [kept, size])
	check(store.plan(store.slots[1]).roster.id == 9507, "Lost old save")
	check(
		store.create(2, full.options()) and store.plan(store.slots[2]).roster.id == 9472,
		"Lost full calendar"
	)
	for name in DirAccess.get_files_at(store.directory):
		DirAccess.remove_absolute(store.directory.path_join(name))
	DirAccess.remove_absolute(store.directory)
