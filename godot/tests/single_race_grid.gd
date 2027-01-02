extends "street_racing.gd"
## Run every actual seat with the normal inputs, gates, AI and classification.
## Optional arguments after -- are circuit slug, driver number, distance
## (1, 3, 10 or full) and weather index. Use all for an unfiltered column.
const SingleRace = preload("res://drive/single_race.gd")
const Entry = preload("res://drive/racing/entry.gd")
var seats := 0
var entrants := {}
var pit_starts := 0
var stops := 0


func _initialize():
	var args := OS.get_cmdline_user_args()
	var circuit := args[0] if args.size() else "all"
	var number := args[1] if args.size() > 1 else "all"
	var distance := args[2] if args.size() > 2 else "1"
	var conditions := int(args[3]) if args.size() > 3 else 0
	check(distance in ["1", "3", "10", "full"], "Distance")
	check(conditions >= 0 and conditions < Weather.NAMES.size(), "Weather")
	if failures:
		quit(1)
		return
	for id in Catalog.entries:
		if circuit != "all" and Catalog.entries[id].slug != circuit.to_lower():
			continue
		var survey := V.survey(id)
		var path := PackedVector3Array()
		for p in survey.path:
			path.append(Vector3(p[0], p[1], p[2]))
		track = Catalog.create(id, Road.new(path, survey.pit, survey))
		var before := track.roster.grid.duplicate(true)
		check(
			(
				track.roster.drivers.size() == (19 if id == V.MELBOURNE else 20)
				and track.roster.teams.size() == 10
			),
			"Grid"
		)
		car = Car.new(track)
		car.assist.steering = 2
		car.assist.braking = 2
		for spec in track.roster.grid:
			var n := int(spec.number)
			if number != "all" and n != int(number):
				continue
			var setup := SingleRace.new(track.roster, n)
			setup.distance = ["1", "3", "10", "full"].find(distance)
			setup.select_weather(conditions)
			play(setup)
		check(track.roster.grid == before, "Race edited the source grid")
	check(seats > 0, "No match")
	if circuit == "all" and number == "all":
		check(seats == 479 and entrants.size() == 24 and pit_starts == 16, "2024 release coverage")
	print(
		(
			"Single Race • %d seats • %d pit starts • %d stops • %d checks • %d failures"
			% [seats, pit_starts, stops, checks, failures]
		)
	)
	quit(int(failures != 0))


func play(setup: SingleRace):
	seats += 1
	entrants[setup.code] = true
	var n := setup.number
	var laps := setup.laps
	var label := "%s %s #%d" % [track.title, setup.code, n]
	var seat: Dictionary = track.roster.drivers[n]
	var mate := track.roster.teammate(n)
	if track.id == V.MELBOURNE and n == 23:
		check(not mate, "Second Williams in Melbourne")
	else:
		check(mate and mate.chassis == seat.chassis and mate.number != n, label + " teammate")
	var pit_start: bool = seat.box.has("pitIndex")
	pit_starts += int(pit_start)
	if laps > 1:
		setup.stop = 1 if laps == 3 else (4 if laps == 10 else roundi(.37 * laps))
	sim = Race.new(car, n, laps)
	setup.apply(sim)
	var row := sim.board.player
	var human := sim.player
	var slot := int(seat.slot) - 1
	check(row == human.row and row.number == n and row.code == "YOU", label + " player")
	check(row.color == Color(seat.color) and human.spec.code == seat.code, label + " team")
	check(sim.board.position == slot + 1 and sim.board.order[slot] == row, label + " slot")
	check(
		(
			sim.rivals.size() == track.roster.grid.size() - 1
			and sim.board.field.size() == track.roster.grid.size()
		),
		label + " occupants"
	)
	for entry in sim.rivals:
		check(not entry.human and entry.number != n, label + " duplicate")
		check(entry.row.code == track.roster.drivers[entry.number].code, label + " rival")
		check(sim.board.field[entry.number] == entry.row, label + " timing")
	check(car.position.distance_to(human.position) < .01, label + " body and simulation")
	check(sim.pit.requested == setup.stop, label + " strategy")
	check(sim.pit.launching == pit_start and row.queued == pit_start, label + " launch")
	if pit_start:
		var before := car.position
		sim.advance(.1, Vector3.UP, false)
		check(row.queued and car.speed == 0. and car.position == before, label + " early release")
		check(not sim.pit.visit and not sim.recover(), label + " counted launch as service")
	else:
		var actual := Track.flat(sim.course.slots[slot].origin)
		check(car.position.distance_to(actual) < .01, label + " grid placement")
	var reference: Array = sim.course.grid[slot].strategy
	if not reference:
		reference = sim.course.grid[int(mate.slot) - 1].strategy
	check(human.box == reference[0].bay, label + " garage")
	var input := Vector3.UP
	var limit := (210 * laps + 160) * 10
	for step in limit:
		if row.done or car.stopped:
			break
		if laps == track.full_laps and not sim.pit.requested and not sim.pit.locked:
			if human.stint.wear >= .81 and row.laps + 1 < laps:
				sim.pit.select("HARD")
				sim.pit.book(sim.pit.available_lap())
		input.z = brake_for_traffic()
		sim.advance(.1, input, false)
	check(row.done and not car.stopped, label + " finish")
	if not row.done:
		print(label, " stopped at ", car.station, " on lap ", car.lap.number, " at ", sim.time)
		return
	var locked := row.end_ms
	sim.complete(300 * 120)
	check(
		sim.finished and sim.board.classified == track.roster.grid.size(),
		label + " missing finishers"
	)
	check(row.done and row.end_ms == locked and row.road_place >= 1, label + " timing")
	check(row.score_ms == locked + row.ruling.outstanding * 1000, label + " penalty")
	check(not row.ruling.disqualified, label + " tyre rule")
	check(sim.board.player == sim.board.order[sim.board.position - 1], label + " place")
	check(not sim.pit.launching and not row.queued, label + " trapped in pit lane")
	check(sim.pit.visits.size() == human.visits, label + " stops")
	check(human.visits == int(laps > 1) if laps <= 10 else human.visits >= 1, label + " strategy")
	stops += human.visits
	var fastest := sim.board.fastest()
	check(fastest != null and fastest.best_ms > 0, label + " no valid lap")
	for result: Entry.Result in sim.board.order:
		check(result.done and result.laps >= 1, label + " result missing")
		if fastest and result.best_ms and not result.ruling.disqualified:
			check(result.best_ms >= fastest.best_ms, label + " fastest lap")
	print(
		(
			"%s • %d laps • P%d → P%d • %d stops • %d classified"
			% [label, row.laps, seat.slot, sim.board.position, human.visits, sim.board.classified]
		)
	)
