extends SceneTree
## Interactive physics, traffic, pit lane and classification. These checks
## need no network, credentials, viewer, rendering backend or game controller.
const Venues = preload("res://venues.gd")
const Road = preload("res://replay/road.gd")
const Monza = preload("res://drive/monza.gd")
const Car = preload("res://drive/car.gd")
const Simulation = preload("res://drive/racing/race.gd")
const Entry = preload("res://drive/racing/entry.gd")
const Contact = preload("res://drive/racing/contact.gd")
const Course = preload("res://drive/racing/course.gd")
const Opponents = preload("res://drive/opponents.gd")
const POWER := Vector3(0., 1., 0.)
var track: Monza
var car: Car
var sim: Simulation
var checks := 0
var failures := 0


func check(ok: bool, reason: String):
	checks += 1
	if not ok:
		failures += 1
		if failures <= 15:
			push_error(reason)


func _initialize():
	var survey := Venues.survey(Venues.MONZA)
	var path := PackedVector3Array()
	for q in survey.path:
		path.append(Vector3(q[0], q[1], q[2]))
	track = Monza.new(Road.new(path, survey.pit, survey))
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 2
	sim = Simulation.new(car)
	var args := OS.get_cmdline_user_args()
	if "--full" in args:
		full(int(args[args.find("--full") + 1]))
	elif "--matrix" in args:
		starts(int(args[args.find("--matrix") + 1]))
	elif "--traffic" in args:
		var index := args.find("--traffic") + 1
		if index < args.size():
			traffic(int(args[index]))
		else:
			for batch in range(1, 13):
				traffic(batch)
	else:
		grid()
		decisions()
		passing()
		slipstream()
		collisions()
		squeezes()
		stopped_queue()
		pit_stop()
		flag()
		consistent()
		pedals()
		full(0, 3)
	print("Interactive racing • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))


func grid():
	check(sim.cars.size() == 20 and sim.rivals.size() == 19, "Missing rivals")
	check(sim.board.order[3] == sim.player.row and sim.player.number == 16, "Seat")
	check(sim.player.station > 245. and sim.player.station < 246., "P4 pose")
	var visits := 0
	var last := 300.
	for entry in sim.cars:
		check(entry.station < last and absf(entry.lane) > 2.4, "Invalid grid")
		check(entry.row == sim.board.order[int(entry.spec.slot) - 1], "Grid order")
		check(entry.pace >= .9 and entry.pace <= 1.025, "Event pace")
		check(is_inf(entry.pit_start), "Stop scheduled in a sprint")
		last = entry.station
		for stop in entry.spec.strategy:
			visits += 1
			check(
				stop.box.size() == 2 and stop.stationary > 0 and stop.stationary < stop.lane,
				"Missing service estimate"
			)
			check(stop.bay >= 246 and stop.bay <= 488, "Service bay")
		for other in sim.cars:
			if other.number < entry.number:
				check(Contact.overlap(entry, other) == Vector3.ZERO, "Overlap on grid")
	check(visits == 30, "Incomplete stop data")


func place(entry: Entry, station: float, lane: float, speed: float):
	entry.row.progress = station
	entry.speed = speed
	entry.requested = speed
	entry.lane = lane
	entry.side_speed = 0.
	entry.target = lane
	entry.commit_until = 0.
	entry.defend_after = 0.
	entry.move = Entry.Move.LINE
	sim.course.sample(entry)
	if entry.human:
		car.position = entry.position
		car.heading = entry.axis.angle()
		car.station = entry.station
		car.lateral = lane
		car.speed = speed


func decisions():
	sim.restart(3)
	var rival := sim.rivals[0]
	var pair: Array[Entry] = [sim.player, rival]
	place(sim.player, 490., 0., 40.)
	place(rival, 471., 0., 58.)
	sim.traffic.plan(pair, 8.)
	check(rival.move == Entry.Move.PASS and absf(rival.target) > 2.7, "No passing lane")
	check(rival.limit < rival.speed, "No braking while still following")
	var blocker := sim.rivals[1]
	place(blocker, 472., rival.target, 59.)
	pair.append(blocker)
	sim.traffic.plan(pair, 11.)
	check(rival.target * blocker.lane < 0., "Cut into an occupied lane")
	pair.pop_back()
	place(sim.player, 480., 0., 70.)
	place(rival, 505., 0., 60.)
	sim.traffic.plan(pair, 12.)
	check(rival.move == Entry.Move.DEFEND and rival.target > 2., "Did not defend inside T1")
	sim.traffic.plan(pair, 14.)
	check(rival.move != Entry.Move.DEFEND, "Repeated defensive move")
	place(sim.player, track.length + 480., 0., 70.)
	place(rival, 504., 0., 60.)
	sim.traffic.plan(pair, 18.)
	check(
		rival.move == Entry.Move.YIELD and rival.target < 0. and rival.limit < 60.,
		"Did not yield when being lapped"
	)
	place(sim.player, 4., 0., 0.)
	place(rival, track.length - 6., 0., 50.)
	sim.traffic.plan(pair, 20.)
	check(
		is_equal_approx(sim.traffic.gap(rival, sim.player), 10.) and rival.limit < 10.,
		"Ignored stopped car across stripe"
	)
	# A faster rival to the left will have to cross our lane to pit.
	# It used to pass here and push the player off on the straight.
	place(sim.player, sim.course.track.pit_in - 180., .1, 54.)
	place(rival, sim.course.track.pit_in - 185., -3., 59.)
	rival.pit_start = sim.course.track.pit_in
	sim.traffic.plan(pair, 24.)
	check(rival.limit < sim.player.speed and rival.target < -2., "Cut across the pit entry")
	place(rival, sim.course.track.pit_in - 185., 3., 59.)
	sim.traffic.plan(pair, 24.05)
	check(rival.limit > rival.speed, "Unnecessary hold on clear pit side")


func passing():
	sim.restart(3)
	var rival := sim.rivals[0]
	var pair: Array[Entry] = [sim.player, rival]
	place(sim.player, 490., 0., 64.)
	place(rival, 477., 0., 64.)
	rival.pace = 1.025
	sim.traffic.plan(pair, 12.)
	check(rival.move == Entry.Move.LINE, "Attacked on reputation without closing")
	rival.requested = 69.
	sim.traffic.plan(pair, 12.05)
	check(rival.move == Entry.Move.PASS, "Faster car trapped at following speed")
	place(sim.player, 480., 0., 72.)
	place(rival, track.length + 505., 0., 62.)
	sim.traffic.plan(pair, 16.)
	check(rival.move == Entry.Move.LINE, "Defended against a lapped driver")
	place(sim.player, 840., 0., 42.)
	place(rival, 817., 0., 58.)
	sim.traffic.plan(pair, 19.)
	check(
		rival.move == Entry.Move.LINE and rival.limit < rival.speed,
		"Dived into a closing gap under braking"
	)
	# A pass may be clear of bodywork but unsafe to cut back across the nose.
	place(sim.player, 605., 0., 80.)
	place(rival, 620., 3.25, 85.)
	sim.traffic.plan(pair, 23.)
	check(rival.target > 3., "No reaction time left after a pass")
	place(sim.player, 570., 0., 80.)
	sim.traffic.plan(pair, 24.)
	check(rival.target < 3., "Stuck in the passing lane")


func slipstream():
	sim.restart(3)
	var rival := sim.rivals[0]
	var pair: Array[Entry] = [sim.player, rival]
	place(sim.player, 450., 0., 70.)
	place(rival, 465., 0., 70.)
	sim.traffic.plan(pair, 12.)
	var tow := sim.player.wake
	check(tow > .9 and tow < 1. and not rival.wake, "Wake direction")
	var other := sim.rivals[1]
	place(other, 485., 0., 70.)
	pair.push_front(other)
	sim.traffic.plan(pair, 12.05)
	check(sim.player.wake == tow and rival.wake > 0., "Added two wakes")
	pair.pop_front()
	place(sim.player, 465., 0., 70.)
	place(rival, 450., 0., 70.)
	sim.traffic.plan(pair, 12.1)
	check(rival.wake == tow and not sim.player.wake, "Different tow for the player")
	rival.protected = true
	sim.traffic.plan(pair, 12.15)
	check(not rival.wake, "Wake during neutralisation")
	rival.protected = false
	rival.pit_start = rival.row.progress + 130.
	sim.traffic.plan(pair, 12.2)
	check(not rival.wake, "Tow on pit approach")
	rival.pit_start = INF
	place(sim.player, 465., 4., 70.)
	sim.traffic.plan(pair, 12.25)
	check(not rival.wake, "Wake outside the slipstream")
	place(sim.player, 465., 0., 30.)
	sim.traffic.plan(pair, 12.3)
	check(not rival.wake, "Tow behind slow car")
	place(sim.player, 837., 0., 70.)
	place(rival, 822., 0., 70.)
	sim.traffic.plan(pair, 12.35)
	check(not rival.wake, "Tow into a braking zone")
	place(sim.player, 465., 0., 70.)
	place(rival, 450., 0., 70.)
	sim.select_performance(Simulation.CarSpec.Mode.LEGACY)
	sim.traffic.plan(pair, 12.4)
	check(not rival.wake, "Slipstream in a Classic season")
	sim.select_performance(Simulation.CarSpec.Mode.EQUAL)
	sim.traffic.plan(pair, 12.45)
	check(rival.wake == tow, "Equal cars lost the tow")
	sim.select_performance(Simulation.CarSpec.Mode.TEAMS)
	sim.restart(3)


func collisions():
	sim.restart(1)
	var ai_pair: Array[Entry] = [sim.rivals[0], sim.rivals[1]]
	place(ai_pair[0], 400., 0., 55.)
	place(ai_pair[1], 405.45, 0., 45.)
	sim.contact.solve(ai_pair, car, 1.)
	check(sim.contact.rival_hits == 1 and car.impact_speed < 0., "Feedback for a rival-only hit")
	sim.restart(1)
	var rival := sim.rivals[0]
	var pair: Array[Entry] = [sim.player, rival]
	# The same close geometry is presentation-only in Recorded GP. It
	# produces a real impulse only when passed to the interactive solver.
	place(sim.player, 400., 0., 55.)
	place(rival, 405.45, 0., 45.)
	var original := rival.position
	var fade := Opponents.fade(original - car.position, sim.player.axis, 8.)
	check(fade > 0. and original == rival.position and car.speed == 55., "Recorded path changed")
	sim.contact.solve(pair, car, 1.)
	check(car.speed < 55. and rival.speed > 45., "No longitudinal exchange")
	check(
		rival.position != original and Contact.overlap(sim.player, rival).z < .001,
		"Interpenetration"
	)
	check(sim.contact.count == 1 and not car.stopped, "Glancing contact stopped the race")
	check(car.impact_speed > 8. and car.impact_speed < 12., "Lost closing speed on first touch")
	car.impact_speed = -1.
	place(sim.player, 400., 0., 35.)
	place(rival, 394.5, 0., 43.)
	sim.contact.solve(pair, car, 1.1)
	check(car.speed > 35. and rival.speed < 43., "Rival could drive through from behind")
	check(sim.contact.count == 1, "Counted one scrape twice")
	check(car.impact_speed < 0., "Repeated feedback for sustained contact")
	place(sim.player, 400., 0., 35.)
	place(rival, 400., 1.95, 35.)
	rival.axis = rival.axis.rotated(-.09)
	var heading := car.heading
	sim.contact.solve(pair, car, 2.)
	check(not is_equal_approx(car.heading, heading), "No side deflection")
	check(car.impact_speed >= 0., "No feedback for a low-speed side contact")
	check(Contact.overlap(sim.player, rival).z < .001, "Side contact unresolved")
	place(rival, 400., -2.5, 35.)
	check(Contact.overlap(sim.player, rival) == Vector3.ZERO, "Blocked clean pass")
	place(rival, 404., 0., 55.)
	rival.axis = rival.axis.rotated(PI * .5)
	check(Contact.overlap(sim.player, rival) == Vector3.ZERO, "Wrong rotated extent")
	place(rival, 403.75, 0., 55.)
	rival.axis = rival.axis.rotated(PI * .5)
	check(Contact.overlap(sim.player, rival).z > 0., "Missed crossing car")
	place(sim.player, 400., 0., 82.)
	place(rival, 406., 0., 0.)
	rival.launch = 10.
	sim.traffic.plan(sim.cars, 0.)
	sim.advance(.125, POWER, false)
	check(car.stopped and sim.contact.crash and car.station < 402., "Tunneled through stopped car")
	check(car.impact_speed > 18., "Stopping the car erased the heavy hit")
	var when := sim.time
	place(rival, 370., 0., 0.)
	check(sim.recover() and not car.stopped and not car.lap.valid, "Crash recovery")
	check(car.impact_speed < 0., "Replayed impact after recovery")
	check(sim.time == when and car.station < 370. and car.lap.next == 0, "Recovered onto traffic")
	check(car.position.distance_to(rival.position) >= 10., "Unsafe recovery")


func stopped_queue():
	# Hard braking compresses a queue behind the player. A neighbour can
	# push a corrected rival back through our tail in the very same tick.
	for mode in Simulation.CarSpec.CHOICES:
		for backwards in [false, true]:
			sim.restart(1)
			sim.select_performance(mode)
			var queue: Array[Entry] = [sim.player]
			for i in 5:
				queue.append(sim.rivals[i])
			for i in queue.size():
				place(queue[i], 500. - 5.52 * i, 0., 0.)
			if backwards:
				queue.reverse()
			sim.traffic.plan(queue, 5.)
			sim.contact.solve(sim.traffic.pairs, car, 5.)
			for i in range(1, queue.size()):
				check(Contact.overlap(queue[i - 1], queue[i]).z < .002, "Residual queue contact")
			check(car.station == 500. and sim.player.row.progress == 500., "Gained ground at rest")
			check(sim.contact.count == 1 and not car.stopped, "Repeated impact in a queue")
	sim.select_performance(Simulation.CarSpec.Mode.TEAMS)


func squeezes():
	# Force the outside driver against the edge on both sides of the car
	# and in both possible pair orders. No correction can give a gate.
	for sign_side in [-1., 1.]:
		for station in [400, 800, 935, 1612, 2650, 3912, 4800, 5470]:
			sim.restart(1)
			var other := sim.rivals[0]
			var limit := minf(
				track.widths[station] + .4,
				track.limit(station, sign_side, track.direction(station))
			)
			place(sim.player, station, (limit - 2.) * sign_side, 48.)
			place(other, station, (limit - .015) * sign_side, 48.)
			var pair: Array[Entry] = [sim.player, other]
			if sign_side < 0.:
				pair.reverse()
			var before := car.lateral
			check(Contact.overlap(sim.player, other).z > .07, "No squeeze to resolve")
			sim.contact.solve(pair, car, 3.)
			check(Contact.overlap(sim.player, other).z < .001, "Pinned against edge")
			check(
				absf(car.lateral) < absf(before) and absf(other.lane) <= limit + .001,
				"No space for rival"
			)
			check(car.position == sim.player.position and car.lateral == sim.player.lane, "Pose")
			check(
				car.station == station and sim.player.row.progress == station and car.lap.next == 0,
				"Contact gave progress"
			)


func pit_stop():
	sim.restart(53)
	var norris := sim.rivals[0]
	check(norris.pit_start == 13. * track.length + sim.course.track.pit_in, "Wrong pit lap")
	var start := norris.pit_start
	place(norris, start - 220., 0., 76.)
	var service_at := -1.
	var box := Vector2.ZERO
	var jump := 0.
	var exit := false
	var held := true
	var limit := 0.
	var max_offset := 0.
	for i in 120 * 72:
		var time := i * Car.STEP
		var before := norris.position
		sim.course.move(norris, time, 53)
		jump = maxf(jump, before.distance_to(norris.position))
		if norris.row.pit:
			max_offset = maxf(max_offset, norris.offset)
			if sim.course.pit_index(norris) > 145. and sim.course.pit_index(norris) < 621.:
				limit = maxf(limit, norris.speed)
			if norris.stopped:
				if service_at < 0.:
					service_at = time
					box = norris.position
				held = held and norris.position.distance_to(box) < .01 and norris.speed == 0.
		elif service_at > 0.:
			exit = true
			break
	check(exit and held and norris.visits == 1 and norris.stop_index == 1, "Pit service")
	check(jump < 1. and max_offset >= 4., "Jumped lane or missed service offset")
	check(limit <= sim.course.limit + .15, "Lane speed %.2f" % limit)
	var seconds := norris.released_at - service_at
	check(absf(seconds - norris.spec.strategy[0].stationary * .001) <= Car.STEP, "Service duration")
	check(norris.compound == "HARD" and norris.pit_start > start, "Tyre or strategy update")


func flag():
	sim.restart(3)
	var b := sim.board
	b.crossing(sim.rivals[0].row, 2, 200000)
	check(not sim.rivals[0].row.done and not b.chequered_ms, "Early flag")
	b.crossing(b.player, 3, 299000)
	b.crossing(sim.rivals[1].row, 2, 299410)
	b.crossing(sim.rivals[0].row, 3, 301120)
	b.rank()
	check(b.player.done and b.order[0] == b.player and b.chequered_ms == 299000, "Winner")
	check(b.order[1].laps == 3 and b.order[2].laps == 2, "Lapped car beat lead lap")
	b.crossing(b.player, 4, 360000)
	check(b.player.end_ms == 299000 and b.classified == 3, "Double classification")


func consistent():
	var signature := []
	for hz in [30, 60, 120, 144, 24]:
		sim.restart(1)
		for i in hz * 18:
			sim.advance(1. / hz, POWER, false)
		check(
			sim.tick == 2160 and absf(sim.time - car.running_time) < .00001, "Clock at %d Hz" % hz
		)
		var positions := sim.cars.map(func(c): return [c.row.progress, c.lane, c.speed, c.target])
		if signature.is_empty():
			signature = positions
		check(positions == signature, "Different race at %d Hz" % hz)
	print("Fixed ticks • launch and Rettifilo matched at 24, 30, 60, 120 and 144 Hz")


func pedals():
	# A short button press on a 90 or 144 Hz display should have precisely
	# the same effect as in Solo. Compare both with the lever held forward.
	var solo := Car.new(track)
	solo.tune = car.tune
	solo.assist.steering = car.assist.steering
	solo.assist.braking = car.assist.braking
	for hz in [30, 59, 75, 90, 144, 240]:
		sim.restart(1)
		solo.grid_start(sim.course.slots[3], sim.course.indices[3])
		var matched := true
		for frame in hz * 2:
			var command := POWER
			if frame == int(hz * .35) or frame % 23 == 5:
				command.z = 1.
			solo.advance(1. / hz, command)
			sim.advance(1. / hz, command, false)
			matched = (
				matched
				and solo.manual_brake == car.manual_brake
				and solo.pending_brake == car.pending_brake
				and solo.throttle == car.throttle
				and solo.brake == car.brake
				and solo.speed == car.speed
				and solo.running_time == car.running_time
			)
		check(matched, "Brake or power return differs from Solo at %d Hz" % hz)


func starts(level: int):
	sim.course.set_level(car, level)
	var count := 0
	for delay in [0., .15, .35, .67, 1., 1.5, 2.25, 3.1, 4.4, 6.2, 10.5, 17.]:
		sim.restart(1)
		for i in 135 * 30:
			sim.advance(1. / 30., POWER if sim.time >= delay else Vector3.ZERO, false)
			if car.stopped or sim.player.row.done:
				break
		check(sim.player.row.done and not car.stopped, "Guided start delayed %.2f s" % delay)
		sim.complete(120 * 35)
		check(sim.finished and sim.board.classified == 20, "Stranded rival at %.2f s" % delay)
		count += sim.contact.count
	print("Guided launches • ", Course.LEVELS[level], " • 12 delays • ", count, " contacts")


func traffic(batch: int):
	# A deterministic mix of weaving, early/late launches and hard braking.
	# Include deliberate crashes. Even the tick that stops a car must leave
	# the two bodies apart. Pass a single batch number to reproduce a failure.
	var rng := RandomNumberGenerator.new()
	rng.seed = batch
	var count := 0
	var heavy := 0
	var largest := 0.
	for trial in 22:
		sim.course.set_level(car, (trial + batch) % 3)
		car.assist.braking = 1 + int(rng.randf() > .32)
		sim.restart(1)
		var delay := rng.randf_range(0., 6.)
		var frequency := rng.randf_range(.18, 1.45)
		var amplitude := rng.randf_range(.3, 1.)
		var phase := rng.randf_range(0., TAU)
		var lift := rng.randf_range(4., 18.)
		var hold := rng.randf_range(.3, 1.7)
		var depth := 0.
		var jump := 0.
		var last := PackedVector2Array()
		for entry in sim.cars:
			last.append(entry.position)
		for i in 120 * 26:
			var steer := amplitude * sin(frequency * sim.time + phase)
			var brake := float(sim.time > lift and sim.time < lift + hold)
			sim.advance(Car.STEP, Vector3(steer, float(sim.time >= delay), brake), false)
			for j in sim.cars.size():
				var pos := sim.cars[j].position
				jump = maxf(jump, pos.distance_to(last[j]))
				last[j] = pos
			var nearby := sim.traffic.pairs
			for k in range(0, nearby.size(), 2):
				depth = maxf(depth, Contact.overlap(nearby[k], nearby[k + 1]).z)
			if car.stopped:
				break
		var label := "Batch %d case %d" % [batch, trial]
		check(depth < .002, "%s overlap %.4f" % [label, depth])
		check(jump < 1.5, "%s jumped %.3f m" % [label, jump])
		check(car.stopped == sim.contact.crash, label + " stopped without hard contact")
		largest = maxf(largest, depth)
		count += sim.contact.count
		heavy += int(sim.contact.crash)
	print(
		"Traffic %d • 22 starts • %d contacts • %d heavy • %.6f m" % [batch, count, heavy, largest]
	)


func full(level: int, laps := 53):
	sim.course.set_level(car, level)
	sim.restart(laps)
	var largest := 0.
	var worst := ""
	var jump := 0.
	var last := PackedVector2Array()
	var pit_count := 0
	var service_count := 0
	var max_service := 0.
	var places := {}
	for rival in sim.rivals:
		last.append(rival.position)
	for i in 120 * 130 * laps:
		if sim.player.row.done:
			sim.complete(1)
		else:
			sim.advance(Car.STEP, POWER, false)
		if hard_stop() or sim.finished:
			break
		if i % 120 == 0:
			places[sim.board.position] = true
		for j in sim.rivals.size():
			var r := sim.rivals[j]
			jump = maxf(jump, r.position.distance_to(last[j]))
			last[j] = r.position
			if r.stopped:
				max_service = maxf(max_service, r.service_until - sim.time)
		for k in range(0, sim.traffic.pairs.size(), 2):
			var a := sim.traffic.pairs[k]
			var b := sim.traffic.pairs[k + 1]
			if not a.on_track or not b.on_track:
				continue
			var depth := Contact.overlap(a, b).z
			if depth > largest:
				largest = depth
				worst = (
					"%s / %s at %.3f s near %.1f m" % [a.row.code, b.row.code, sim.time, a.station]
				)
	for rival in sim.rivals:
		if laps == 53:
			pit_count += rival.plan.size()
		service_count += rival.visits
		check(
			rival.row.done and rival.row.end_ms >= sim.board.chequered_ms,
			"Missing flag " + rival.row.code
		)
	check(largest < .025, "Overlap %.3f m, %s" % [largest, worst])
	check(jump < 1.5, "Discontinuous rival movement %.2f m" % jump)
	check(sim.finished and sim.board.classified == 20, "No full classification")
	check(
		sim.board.order[0].laps == laps and sim.board.order[0].end_ms == sim.board.chequered_ms,
		"Winner did not get flag first"
	)
	check(sim.board.order[sim.board.position - 1] == sim.player.row, "Lost player")
	check(service_count == pit_count and (laps != 53 or max_service > 10.), "Missing pit strategy")
	check(places.size() > 1 and sim.traffic.passes and sim.traffic.defences, "Uncontested race")
	if laps == 53:
		check(pit_count == 30, "Expected 29 historical visits and one simulated stop")
		check(sim.board.player.ruling.disqualified, "No-stop player classified")
		check(sim.traffic.yields > 0, "Never yielded")
	for i in range(1, 20):
		check(
			Simulation.Table.ahead(sim.board.order[i - 1], sim.board.order[i]),
			"Wrong finishing order"
		)
	print(
		"Flag • ",
		Course.LEVELS[level],
		" • ",
		laps,
		" laps • P",
		sim.board.position,
		" after ",
		sim.board.player.laps,
		" laps • ",
		service_count,
		" stops • ",
		sim.contact.count,
		" player contacts • max penetration ",
		largest,
		" m • max movement ",
		jump,
		" m/tick"
	)


func hard_stop() -> bool:
	if not car.stopped:
		return false
	check(false, "Unexpected stop %.3f s, %s" % [sim.time, sim.contact.last_code])
	return true
