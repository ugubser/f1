extends "street_racing.gd"
## Drive all timed laps and races through the real car and rival logic,
## closing and reopening the store between each result. Optional arguments
## after -- are number, GP distance (1, 3, 10, full), weather, pace,
## round count, rules (0 Relaxed, 1 Standard, 2 Strict) and performance
## (0 Teams, 1 Equal).
const Saves = preload("res://drive/campaign/saves.gd")
const Run = preload("res://drive/weekend/run.gd")
const Weekend = Run.Weekend
var file := "user://weekend-%d/viewer.cfg" % OS.get_process_id()
var store: Saves
var season: Saves.Championship
var timed_laps := 0
var race_laps := 0
var pts := 0
var performance := 0


func _initialize():
	var args := OS.get_cmdline_user_args()
	var number := int(args[0]) if args.size() else 16
	var distance := ["1", "3", "10", "full"].find(args[1] if args.size() > 1 else "1")
	var sky := int(args[2]) if args.size() > 2 else 0
	var level := int(args[3]) if args.size() > 3 else 0
	var count := int(args[4]) if args.size() > 4 else Saves.Calendar.SESSIONS.size()
	var rules := int(args[5]) if args.size() > 5 else 1
	performance = int(args[6]) if args.size() > 6 else 0
	if count < 1 or count > Saves.Calendar.SESSIONS.size():
		push_error("Choose a round count between 1 and %d." % Saves.Calendar.SESSIONS.size())
		quit(1)
		return
	store = Saves.new(file)
	check(
		store.create(
			0,
			{
				"player": number,
				"distance": distance,
				"pace": level,
				"performance": performance,
				"rules": rules,
				"weather": sky,
				"weekends": true
			}
		),
		"Create " + store.message
	)
	if not failures:
		season = store.slots[0]
		for i in count:
			play_round(i)
			if failures:
				break
	if not failures:
		check(
			season.next == count and season.finished == (count == Saves.Calendar.SESSIONS.size()),
			"Last race"
		)
		for i in count:
			var sprint: Dictionary = season.meetings[i].sprint
			check((not sprint.is_empty()) == season.calendar.has_sprint(i), "Sprint calendar")
			if sprint:
				check(sprint.rows.size() == season.calendar.events[i].grid.size(), "Sprint history")
		check(season.table.drivers[number].starts == count, "Grand Prix starts")
		check(season.table.drivers[number].points == pts, "Missing player points")
		if count == Saves.Calendar.SESSIONS.size():
			check(season.current == null and not store.plan(season), "Continued past finale")
	for side in 2:
		if FileAccess.file_exists(store.path(0, side)):
			DirAccess.remove_absolute(store.path(0, side))
	DirAccess.remove_absolute(store.directory)
	DirAccess.remove_absolute(file.get_base_dir())
	print(
		(
			"Weekends #%d • %d timed laps • %d racing laps • %d pts • %d checks • %d failures"
			% [number, timed_laps, race_laps, pts, checks, failures]
		)
	)
	quit(int(failures > 0))


func play_round(i: int):
	var id: int = Saves.Calendar.SESSIONS[i]
	var survey := V.survey(id)
	var path := PackedVector3Array()
	for p in survey.path:
		path.append(Vector3(p[0], p[1], p[2]))
	track = Catalog.create(id, Road.new(path, survey.pit, survey))
	check(season.next == i and season.current.stage == "FP1", "Round transition")
	for step in 60:
		var w := season.current
		if failures or not w or season.next != i:
			break
		var options := store.plan(season)
		track.roster = options.roster
		car = Car.new(track)
		car.assist.steering = 2
		car.assist.braking = 1 if options.pace == 1 else 2
		var label := "%s %s %s" % [track.title, options.code, w.stage]
		check(
			options.performance == performance and w.performance == performance,
			label + " team setup"
		)
		check(options.number == season.player and options.weekend == w, label + " setup")
		if w.timed:
			time_lap(w, label)
		else:
			race_session(w, options, label)
		if not failures:
			reopen()
	check(season.next == i + 1, "Round incomplete")


func reopen():
	var revision := store.slots[0].revision
	store = Saves.new(file)
	season = store.slots[0]
	check(season and season.revision == revision and not store.notices[0], "Recovery")
	check(season.performance == performance, "Performance on reload")
	check(season.table.drivers[season.player].points == pts, "Player score on reload")


func time_lap(w: Weekend, label: String):
	var run := Run.new(w, car)
	check(
		car.tune.mode == performance and car.tune.chassis == w.field.drivers[w.player].chassis,
		label + " car"
	)
	check(car.practice_set.compound == w.Timing.compound(w.stage), label + " compound")
	for frame in 2800:
		if run.finished:
			break
		if not run.waiting(.1):
			car.advance(.1, Vector3.UP)
			run.observe(car)
	check(
		run.finished and run.action.cause == 0 and run.action.splits == Array(car.lap.last_splits),
		label + " invalid flying lap"
	)
	if failures:
		return
	timed_laps += 1
	check(store.progress(season, season.next, run.action), label + " lap " + store.message)
	check(not store.progress(season, season.next, run.action), label + " duplicate")
	reopen()
	var sheet := season.current.current
	check(
		sheet.runs == 1 and sheet.valid == 1 and sheet.best[2] == car.lap.last_splits[2],
		label + " missing best"
	)
	print(label, "    ", sheet.best[2], " ms   P", sheet.position, " / ", sheet.order.size())
	check(
		store.progress(season, season.next, {"stage": w.stage, "kind": "end"}),
		label + " advance " + store.message
	)


func race_session(w: Weekend, options: Saves.SingleRace, label: String):
	var laps := options.laps
	var sprint := w.stage == "Sprint"
	var expected := w.sprint_laps if sprint else w.grand_laps
	sim = Race.new(car, options.number, laps)
	if laps >= 10 and not sprint:
		options.stop = 4 if laps == 10 else roundi(.37 * laps)
	options.apply(sim)
	check(sim.performance == performance and car.tune == sim.player.tune, label + " race car")
	check(sim.sprint == sprint and laps == expected and w.matches(sim), label + " grid")
	check(not store.finish(season, season.next, sim), label + " scored early")
	check(
		(
			sim.board.player.queued
			== (w.grids[w.stage].rules.get(w.player, [0])[0] == Weekend.Grid.PIT)
		),
		label + " pit start"
	)
	if sprint:
		for entry in sim.cars:
			check(not entry.row.ruling.compulsory, label + " tyre rule")
			if not sim.weather.wet:
				check(not entry.plan, label + " unexpected plan")
	if failures:
		return
	var input := Vector3.UP
	for step in (250 * laps + 320) * 10:
		if sim.player.row.done or car.stopped:
			break
		if (
			laps == track.full_laps
			and not sim.pit.requested
			and not sim.pit.locked
			and sim.player.stint.wear >= .81
			and sim.player.row.laps + 1 < laps
		):
			sim.pit.select("HARD")
			sim.pit.book(sim.pit.available_lap())
		input.z = brake_for_traffic()
		sim.advance(.1, input, false)
	if car.stopped or not sim.player.row.done:
		print(
			label,
			" lap ",
			car.lap.number,
			" station ",
			car.station,
			" offset ",
			car.lateral,
			" crash ",
			car.crashed,
			" contact ",
			sim.contact.last_code,
			" closing ",
			sim.contact.closing_speed,
			" age ",
			sim.time - sim.contact.last_time,
			" pit ",
			sim.pit.in_lane,
			" tyre wear ",
			sim.player.stint.wear
		)
	check(sim.player.row.done and not car.stopped, label + " stopped at " + str(car.station))
	if failures:
		return
	sim.complete(320 * 120)
	check(
		sim.finished and sim.board.classified == w.field.grid.size(), label + " missing finishers"
	)
	check(not store.finish(season, season.next + 1, sim), label + " wrong round")
	check(store.finish(season, season.next, sim), label + " score " + store.message)
	if failures:
		return
	check(not store.finish(season, season.next, sim), label + " repeated finish")
	var after := store.slots[0]
	var event: Weekend = after.meetings[season.next]
	var result := event.sprint if sprint else event.race
	check(after.next == season.next + int(not sprint), label + " round number")
	check(event.stage == ("Q1" if sprint else ""), label + " next stage")
	var sum := 0
	for j in w.field.grid.size():
		var row: Dictionary = result.rows[j]
		check(row.number == sim.board.order[j].number, label + " order")
		sum += row.points
		if sprint:
			check(row.points == maxi(0, 8 - j) and not row.bonus, label + " Sprint points")
			if not sim.weather.wet:
				check(row.stops == 0, label + " tyre stop")
	if sprint:
		check(
			after.scored and sum == 36 and after.next == season.next,
			label + " preliminary standings"
		)
		for d in after.table.driver_order:
			var before = season.table.people.get(after.calendar.drivers[d.key].code)
			check(
				(
					d.starts == (before.starts if before else 0)
					and d.wins == (before.wins if before else 0)
				),
				label + " Sprint counted as GP"
			)
	race_laps += result.player.laps
	pts += result.player.points
	var total := 0
	for meeting in after.meetings:
		for finish in [meeting.sprint, meeting.race]:
			for row in finish.get("rows", []):
				total += row.points
	for order in [after.table.team_order, after.table.driver_order]:
		var awarded := 0
		for entry in order:
			awarded += entry.points
		check(awarded == total, label + " championship points")
	print(
		label,
		"    ",
		result.player.laps,
		"/",
		laps,
		" laps   P",
		sim.player.spec.slot,
		" → P",
		result.player.place,
		"   +",
		result.player.points,
		" pts   ",
		total,
		" awarded"
	)
