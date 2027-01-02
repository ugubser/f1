extends "street_racing.gd"
## Exercise the championship through actual finishes. Optional arguments
## after -- are car number, distance (1, 3, 10 or full), weather, pace
## rules and performance (0 Teams, 1 Equal). All choices are zero-based.
const Saves = preload("res://drive/campaign/saves.gd")
const Championship = preload("res://drive/campaign/championship.gd")
const Calendar = preload("res://drive/campaign/calendar.gd")
var root_file := "user://season-check-%d/viewer.cfg" % OS.get_process_id()
var store: Saves
var total_laps := 0
var services := 0
var starts := 0


func _initialize():
	var args := OS.get_cmdline_user_args()
	var player := int(args[0]) if args.size() else 43
	var distance := ["1", "3", "10", "full"].find(args[1] if args.size() > 1 else "1")
	var weather := int(args[2]) if args.size() > 2 else 0
	var pace := int(args[3]) if args.size() > 3 else 0
	var rules := int(args[4]) if args.size() > 4 else 1
	var performance := int(args[5]) if args.size() > 5 else 0
	store = Saves.new(root_file)
	var options := {
		"performance": performance,
		"player": player,
		"distance": distance,
		"weather": weather,
		"pace": pace,
		"rules": rules
	}
	check(store.create(0, options), "Create season " + store.message)
	if not failures:
		for i in Calendar.SESSIONS.size():
			play_round(i, player)
			if failures:
				break
	if not failures:
		var season := store.slots[0]
		check(season.finished and store.plan(season) == null, "Season did not end")
		print(
			"CHAMPIONS • ",
			season.table.driver_order[0].name,
			" • ",
			season.table.team_order[0].name,
			" • P",
			season.table.drivers[player].rank,
			" • ",
			season.table.drivers[player].points,
			" pts"
		)
	for i in 2:
		if FileAccess.file_exists(store.path(0, i)):
			DirAccess.remove_absolute(store.path(0, i))
	DirAccess.remove_absolute(store.directory)
	DirAccess.remove_absolute(root_file.get_base_dir())
	print(
		(
			"Campaign #%d • %d laps • %d pit starts • %d stops • %d checks • %d failures"
			% [player, total_laps, starts, services, checks, failures]
		)
	)
	quit(int(failures > 0))


func play_round(i: int, player: int):
	store = Saves.new(root_file)
	var season := store.slots[0]
	check(season and season.player == player and season.next == i, "Incorrect resume")
	if not season:
		return
	var settings := store.plan(season)
	var id: int = Calendar.SESSIONS[i]
	var survey := V.survey(id)
	var path := PackedVector3Array()
	for p in survey.path:
		path.append(Vector3(p[0], p[1], p[2]))
	track = Catalog.create(id, Road.new(path, survey.pit, survey))
	track.roster = settings.roster
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 2
	var laps := settings.laps
	var label := "%s %s" % [track.title, season.info.code]
	sim = Race.new(car, player, laps)
	if laps > 1:
		settings.stop = 1 if laps == 3 else (4 if laps == 10 else roundi(.37 * laps))
	settings.apply(sim)
	check(
		sim.performance == season.performance and car.tune == sim.player.tune, label + " race car"
	)
	check(
		sim.board.player.number == player and sim.board.field.size() == settings.roster.grid.size(),
		label + " seat"
	)
	check(sim.preset == season.sky(i) and sim.board.distance == laps, label + " options")
	check(
		sim.board.player.queued == settings.roster.drivers[player].box.has("pitIndex"),
		label + " start"
	)
	starts += int(sim.pit.launching)
	check(
		not store.finish(season, i, sim) and season.next == i, label + " provisional result scored"
	)
	var input := Vector3.UP
	for step in (250 * laps + 300) * 10:
		if sim.player.row.done or car.stopped:
			break
		if laps == track.full_laps and not sim.pit.requested and not sim.pit.locked:
			if sim.player.stint.wear >= .81 and sim.player.row.laps + 1 < laps:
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
	check(sim.player.row.done and not car.stopped, label + " finish")
	if not sim.player.row.done:
		return
	sim.complete(320 * 120)
	check(
		sim.finished and sim.board.classified == settings.roster.grid.size(), label + " provisional"
	)
	check(not store.finish(season, i + 1, sim), label + " future result")
	check(store.finish(season, i, sim), label + " save " + store.message)
	if failures:
		return
	check(not store.finish(season, i, sim), label + " double score")
	store = Saves.new(root_file)
	var after := store.slots[0]
	check(after.next == i + 1 and after.results.size() == i + 1, label + " lost score")
	if after.next != i + 1:
		return
	var race: Dictionary = after.results[i]
	var best := sim.board.fastest()
	if best:
		check(
			race.fastest.number == best.number and race.fastest.best == best.best_ms,
			label + " fastest"
		)
	var driver_points := 0
	var team_points := 0
	for entry in after.table.driver_order:
		driver_points += entry.points
	for entry in after.table.team_order:
		team_points += entry.points
	var expected := 0
	for round_data in after.results:
		for row in round_data.rows:
			expected += row.points
	check(expected == team_points and expected == driver_points, label + " points differ")
	check(after.table.drivers[player].starts == i + 1, label + " lost driver")
	for j in settings.roster.grid.size():
		var actual: Dictionary = race.rows[j]
		var source = sim.board.order[j]
		check(
			actual.number == source.number and actual.dsq == source.ruling.disqualified,
			label + " order"
		)
		check(actual.time + actual.added * 1000 == source.score_ms, label + " penalty")
		var bonus := best and best == source and j < 10
		var pts: int = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1][j] if j < 10 and not actual.dsq else 0
		check(actual.points == pts + int(bonus), label + " score")
	total_laps += race.player.laps
	services += race.player.stops
	print(
		(
			"%s • %d/%d laps • P%d • %d pts • %d total • %d stops • %d classified"
			% [
				label,
				race.player.laps,
				laps,
				race.player.place,
				race.player.points,
				after.table.drivers[player].points,
				race.player.stops,
				race.rows.size()
			]
		)
	)
