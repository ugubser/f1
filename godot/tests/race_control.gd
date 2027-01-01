extends "racing.gd"
## Reproducible incident, order, suspension, timing and restart tests.
## --drill 1/2/3 [pace] [distance] exercises an entire driving session.
## Append --classic for the exact incident sequence in older campaigns.
## --yellow checks 150 velocities and gaps approaching a local caution.
const Director = preload("res://drive/racing/director.gd")
const PHASE = Director.Phase
const DRILL = Director.Drill


func _initialize():
	var survey := Venues.survey(Venues.MONZA)
	var path := PackedVector3Array()
	for p in survey.path:
		path.append(Vector3(p[0], p[1], p[2]))
	track = Monza.new(Road.new(path, survey.pit, survey))
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 2
	sim = Simulation.new(car)
	var args := OS.get_cmdline_user_args()
	if "--yellow" in args:
		for speed in [56., 65., 72., 81., 88.]:
			for gap in [8., 10., 12., 15., 17., 19., 21., 24., 30., 40.]:
				for delta in [-3., 0., 3.]:
					yellow_queue(gap, speed, speed + delta)
	elif "--drill" in args:
		if "--classic" in args:
			sim.select_performance(Simulation.CarSpec.Mode.LEGACY)
		var start := args.find("--drill") + 1
		var mode := int(args[start])
		var level := int(args[start + 1]) if args.size() > start + 1 else 0
		var laps := int(args[start + 2]) if args.size() > start + 2 else 10
		race_control(mode, level, laps)
	else:
		incidents()
		passes()
		paused_clocks()
		controlled_ticks()
		pit_turnoff()
		late_caution()
		race_control(DRILL.SUSPEND, 0, 3)
		for mode in Simulation.CarSpec.CHOICES:
			yellow_queue(12., 88., 88., mode)
			yellow_queue(19., 88., 85., mode)
			automatic_braking(mode)
	print("Race control • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))


func yellow_queue(
	gap: float, speed: float, rear_speed: float, mode := Simulation.CarSpec.Mode.TEAMS
):
	# Monza, approaching Ascari. The lead car reaches the yellow before
	# Ricciardo. Both must brake without relying on a contact correction.
	sim.restart(53)
	sim.select_performance(mode)
	sim.course.set_level(car, 2)
	sim.tick = 1200
	sim.time = 10.
	var rival: Entry
	for entry in sim.rivals:
		if entry.number == 3:
			rival = entry
	car.rolling_start(3606, speed * 3.6)
	place(sim.player, 3606., 0., speed)
	place(rival, 3606. - gap, -.105, rear_speed)
	car.throttle = 1.
	sim.player.stint.fit("HARD", true)
	rival.stint.fit("HARD", true)
	sim.control.incident(7.4, 4068.3, sim.time)
	var closest := INF
	var approach := false
	for tick in 380:
		sim.advance(Car.STEP, POWER, false)
		closest = minf(closest, sim.traffic.gap(rival, sim.player))
		if sim.player.protected and not rival.protected:
			approach = true
	var label := "Yellow %.0f m at %.0f and %.0f m/s" % [gap, speed, rear_speed]
	check(approach and rival.protected and sim.player.protected, label + " lost local caution")
	check(sim.contact.count == 0 and closest > 2. * Contact.HALF_LENGTH, label + " contact")
	check(rival.row.ruling.collisions == 0 and rival.speed < 47., label + " failed to slow")


func automatic_braking(mode: int):
	# A local flag alone does not excuse a rear impact. An enforced stop
	# with no braking capacity left still triggers the normal impact response.
	for forced in [false, true]:
		sim.restart(3)
		sim.select_performance(mode)
		var rear := sim.rivals[0]
		place(sim.player, 400., 0., 35.)
		place(rear, 394.5, 0., 45.)
		sim.player.protected = true
		rear.protected = true
		rear.race_limit = 30. if forced else 45.
		var pair: Array[Entry] = [sim.player, rear]
		sim.contact.solve(pair, car, 10.)
		check(sim.contact.count == 1 and sim.contact.severity > 8., "Lost caution impact")
		check(rear.row.ruling.outstanding == (0 if forced else 5), "Wrong caution penalty")


func incidents():
	sim.restart(3)
	var d := sim.control
	d.incident(2., 800., 1.)
	check(d.phase == PHASE.GREEN, "Scrape deployed flags")
	d.incident(7., 24., 1.)
	check(d.local(track.length - 92.) and not d.local(801.), "Local warning across stripe")
	d.plan(sim.cars, 1., false)
	check(not sim.player.protected, "Unaffected player slowed")
	d.tick(sim.cars, 9., false)
	check(d.phase == PHASE.GREEN, "Yellow did not clear")
	d.incident(13., 660., 15.)
	d.plan(sim.cars, 15., false)
	check(sim.player.protected and not sim.rivals[-1].protected, "Yellow too broad")
	d.tick(sim.cars, 20., false)
	check(d.vsc and not d.escort.visible, "VSC used a physical car")
	d.tick(sim.cars, 43., false)
	check(d.phase == PHASE.ENDING, "VSC ending omitted")
	d.tick(sim.cars, 54.99, false)
	check(d.vsc, "Early VSC release")
	d.tick(sim.cars, 55., false)
	d.plan(sim.cars, 55., false)
	check(not sim.player.protected and is_inf(sim.player.race_limit), "Stale caution")
	d.incident(18.5, 500., 61.)
	d.incident(33., 530., 62.)
	d.tick(sim.cars, 66., false)
	check(d.phase == PHASE.STOPPING, "Blocked track did not escalate")
	sim.restart(10)
	check(sim.control.count == 0 and not sim.control.escort.visible, "Flags leaked into restart")


func passes():
	var d := sim.control
	var first := sim.rivals[0]
	var second := sim.rivals[1]
	var pair: Array[Entry] = [first, second]
	place(first, track.length + 5., .3, 31.)
	place(second, track.length - 12., -2.85, 38.)
	d.transition(PHASE.VSC, 10.)
	d.plan(pair, 16., false)
	check(second.guard_number == first.number, "Failed to watch across the stripe")
	place(second, track.length + 8., -2.85, 35.)
	d.plan(pair, 16.6, false)
	check(second.row.ruling.outstanding == 5, "Caution pass ignored")
	d.plan(pair, 16.65, false)
	check(second.row.ruling.outstanding == 5, "Repeated pass penalty")
	place(second, track.length - 9., -2.85, 34.)
	d.plan(pair, 20., false)
	first.row.pit = true
	place(second, track.length + 7., -2.85, 34.)
	d.plan(pair, 21., false)
	check(second.row.ruling.outstanding == 5, "Penalised passing the pit lane")
	first.row.pit = false
	d.transition(PHASE.GREEN, 24.)
	place(sim.player, 234., -1., 45.)
	place(first, track.length + 199., 1., 54.)
	check(d.lapping(sim.player, pair) == first.row.code, "No blue flag")
	place(first, track.length + 245., 1., 54.)
	check(d.lapping(sim.player, pair) == "", "Blue flag after pass")


func paused_clocks():
	sim.restart(10)
	var d := sim.control
	sim.pit.book(4)
	for i in 60:
		sim.advance(.125, POWER, false)
	d.transition(PHASE.STOPPING, sim.time)
	for i in 120:
		sim.advance(.125, POWER, false)
		if d.suspended:
			break
	check(d.suspended and car.speed < .001, "Unstopped red")
	var state := snapshot()
	check(not sim.recover(), "Moved under red")
	for i in 40:
		sim.advance(.125, POWER, false)
	check(state == snapshot(), "Clock, tyre, service or position changed under red")
	check(d.hold_ticks >= 225 and d.hold_ticks <= 240, "Wrong countdown")
	for i in 28:
		sim.advance(.125, Vector3(0., 1., 1.), false)
	check(d.convoy and d.escort.visible, "Missing rolling restart")
	check(car.speed == 0. and car.throttle == 0. and car.manual_brake, "Brake override")
	check(sim.pit.requested == 4, "Lost pit strategy")
	sim.advance(.125, Vector3.ZERO, false)
	check(car.speed == 0., "Idle driver forced to follow safety car")


func snapshot() -> Array:
	var state := [sim.tick, car.running_time, car.lap.elapsed, sim.board.position]
	for e in sim.cars:
		state.append([e.row.progress, e.speed, e.stint.temperature, e.stint.wear, e.service_until])
	return state


func controlled_ticks():
	var signature := []
	for hz in [24, 30, 60, 120, 144]:
		sim.restart(10)
		sim.control.drill = DRILL.SUSPEND
		for i in hz * 39:
			sim.advance(1. / hz, POWER, false)
		check(sim.tick == 32 * 120 and sim.control.convoy, "Red duration at %d Hz" % hz)
		var state := snapshot()
		state.append(sim.control.escort.station)
		if signature.is_empty():
			signature = state
		check(state == signature, "Restart changed at %d Hz" % hz)


func pit_turnoff():
	# A racing car and the safety car can take the same pit fork. At
	# normal restart pace the Ferrari previously drove through the GT.
	sim.restart(3)
	sim.pit.book(1)
	var d := sim.control
	d.drill = DRILL.SUSPEND
	var sc := d.escort
	var closest := INF
	var top := 0.
	var shared := false
	for i in 210 * 120:
		sim.advance(Car.STEP, POWER, false)
		if car.stopped or sim.player.visits:
			break
		if not sc.in_lane:
			continue
		var location := Monza.flat(sc.pose().origin)
		for entry in sim.cars:
			closest = minf(closest, location.distance_to(entry.position))
		if sc.lane_metres >= sim.course.limit_start:
			top = maxf(top, sc.speed)
		if sim.pit.in_lane and not sc.parked:
			shared = true
	check(shared and sim.player.visits == 1, "Missing stop behind the escort")
	check(closest > 4., "Overlapped safety car at fork or on pit apron")
	check(top > 20. and top <= sim.course.limit + .001, "Escort broke pit speed")
	check(sc.parked and sc.speed == 0. and not sc.flash, "Safety car not parked")
	check(is_inf(sim.player.race_limit), "Pit-lane speed restriction leaked")
	print("Shared fork • minimum distance %.2f m • limiter %.2f km/h" % [closest, top * 3.6])


func late_caution():
	# A finisher still has a visible run-out. It may not accelerate
	# through the escort, and must never receive a second result.
	sim.restart(1)
	var d := sim.control
	d.drill = DRILL.OFF
	var fired := false
	var closest := INF
	var flag := 0
	for i in 190 * 120:
		if sim.time >= 83. and not fired:
			d.incident(20., car.station, sim.time)
			fired = true
		if sim.player.row.done:
			sim.complete(1)
		else:
			sim.advance(Car.STEP, POWER, false)
		if not flag:
			flag = sim.board.chequered_ms
		if sim.finished or car.stopped:
			break
		if not flag or not d.convoy:
			continue
		var location := Monza.flat(d.escort.pose().origin)
		for entry in sim.rivals:
			if entry.on_track and entry.row.done:
				closest = minf(closest, location.distance_to(entry.position))
	check(flag > 0 and flag == sim.board.chequered_ms and sim.finished, "No flag under SC")
	check(is_finite(closest) and closest > 7., "Run-out passed safety car")


func check_results(
	drill: int, level: int, laps: int, phases: Dictionary, contacts: Array, late_glance: bool
):
	# The original car and rival speeds produced these specific encounters.
	# Keep their exact lap, stop count, ruling and flag checks for Classic campaigns.
	var expected := []
	var after_stop := 0
	var virtual := int(drill == DRILL.VIRTUAL)
	if sim.performance == Simulation.CarSpec.Mode.LEGACY:
		match [drill, level, laps]:
			[DRILL.ESCORT, 1, 10]:
				expected = [[3, "MAG", 0]]
			[DRILL.SUSPEND, 1, 53]:
				expected = [[3, "STR", 0]]
				virtual += 1
			[DRILL.VIRTUAL, 2, 53]:
				check(late_glance, "Missing lap 42 glancing contact after the stop")
				virtual += 1
	elif (
		sim.performance == Simulation.CarSpec.Mode.TEAMS
		and [drill, level, laps] == [DRILL.ESCORT, 2, 53]
	):
		# The scripted driver keeps accelerating into Ricciardo under
		# green on lap 46. With no further stop the five seconds belong
		# in the classification, after the second caution clears.
		expected = [[46, "RIC", 1]]
		after_stop = 5
		virtual += 1
		check(sim.player.visits == 1, "Expected a single stop before the late contact")
	check(contacts == expected, "Unexpected green-flag incidents %s" % str(contacts))
	check(phases.get(PHASE.VSC, 0) == virtual, "Missing or unexpected VSC")
	check(phases.get(PHASE.ENDING, 0) == virtual, "Missing VSC ending")
	check(sim.control.phase == PHASE.GREEN, "Race did not resume")
	for driver in sim.cars:
		var row := driver.row
		var issued := 5 * expected.size() if driver.human else 0
		var pending := after_stop if driver.human else 0
		check(not row.ruling.disqualified, row.code + " missed a set")
		check(row.ruling.served == issued - pending, row.code + " time served at stop")
		check(row.ruling.outstanding == pending, row.code + " outstanding penalty")
		check(row.score_ms == row.end_ms + 1000 * pending, row.code + " adjusted finish")


func race_control(drill: int, level: int, laps: int):
	sim.restart(laps)
	sim.course.set_level(car, level)
	var d := sim.control
	d.drill = drill
	if laps >= 10:
		sim.pit.book(sim.pit.suggested_lap())
	var phases := {}
	var gap := INF
	var worst := 0.
	var hold := 0
	var late_release := false
	var crossed := false
	var previous := sim.board.position
	var sc_pass := false
	var contacts := []
	var late_glance := false
	var rule := sim.player.row.ruling
	for i in 120 * (140 * laps + 170):
		var prior := d.phase
		var racing := prior == PHASE.GREEN and not sim.player.protected
		if sim.player.row.done:
			sim.complete(1)
		else:
			sim.advance(Car.STEP, POWER, false)
		if (
			sim.contact.last_time == sim.time
			and sim.contact.last_code == "RIC"
			and car.lap.number == 42
			and racing
			and sim.player.visits > 0
			and sim.contact.severity >= 8.
			and d.phase == PHASE.YELLOW
		):
			for rival in sim.rivals:
				if rival.row.code == "RIC":
					late_glance = absf(rival.lane - sim.player.lane) > 1.35
		if rule.collisions > contacts.size():
			check(racing and sim.contact.severity >= 8., "Penalty during automatic pace control")
			check(d.phase == PHASE.YELLOW and rule.outstanding == 5, "Missed impact or penalty")
			contacts.append([car.lap.number, sim.contact.last_code, sim.player.visits])
		if prior != d.phase:
			phases[d.phase] = phases.get(d.phase, 0) + 1
		if sim.finished or car.stopped:
			break
		if d.suspended:
			hold += 1
		if d.convoy:
			for driver in sim.cars:
				if not driver.row.pit:
					gap = minf(gap, fposmod(d.escort.station - driver.station, track.length))
			if sim.board.position < previous and not sim.pit.in_lane:
				sc_pass = true
		if d.phase == PHASE.GREEN and d.green_until > 0. and sim.player.release_line > 0.:
			late_release = true
		if late_release and not sim.player.protected:
			crossed = true
		previous = sim.board.position
		if d.phase != PHASE.GREEN:
			for k in range(0, sim.traffic.pairs.size(), 2):
				var pair := sim.traffic.pairs
				worst = maxf(worst, Contact.overlap(pair[k], pair[k + 1]).z)
	check(sim.finished and not car.stopped and sim.board.classified == 20, "No classification")
	check(phases.has(PHASE.YELLOW) and d.rehearsed, "No local warning")
	check(hold == (Director.HOLD_TICKS if drill == DRILL.SUSPEND else 0), "Red clock mismatch")
	check(worst < .025, "Queue interpenetration")
	if drill == DRILL.VIRTUAL:
		check(not phases.has(PHASE.SAFETY), "SC under VSC")
	else:
		check(phases.has(PHASE.SAFETY) and phases.has(PHASE.IN_LAP), "No safety car in-lap")
		check(phases.has(PHASE.RESTART) and gap > 7., "Unsafe escort release")
		check(not sc_pass, "Overtook under SC")
		if level == 0 and laps > 1:
			check(late_release and crossed, "Missing personal restart line")
	check_results(drill, level, laps, phases, contacts, late_glance)
	check(sim.board.invalid_laps == 0, "Invalid driving line")
	print(
		"Drill ",
		drill,
		" • ",
		Course.LEVELS[level],
		" • ",
		laps,
		" laps • P",
		sim.board.position,
		" • ",
		sim.board.player.end_ms,
		" ms • ",
		d.history
	)
