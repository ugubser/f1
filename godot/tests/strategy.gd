extends SceneTree
## Independent of the viewer and historical feed. The short lane checks
## start from an explicit approach state. --plans runs complete races.
const Venues = preload("res://venues.gd")
const Road = preload("res://replay/road.gd")
const Monza = preload("res://drive/monza.gd")
const Car = preload("res://drive/car.gd")
const Standings = preload("res://drive/standings.gd")
const Race = preload("res://drive/racing/race.gd")
const Course = preload("res://drive/racing/course.gd")
const Stint = preload("res://drive/racing/stint.gd")
const Entry = preload("res://drive/racing/entry.gd")
const Contact = preload("res://drive/racing/contact.gd")
const BRAKE := Vector3(0., 1., 1.)
var checks := 0
var failures := 0
var car: Car
var sim: Race


func check(ok: bool, reason: String):
	checks += 1
	if not ok:
		failures += 1
		if failures < 20:
			push_error(reason)


func _initialize():
	var survey := Venues.survey(Venues.MONZA)
	var path := PackedVector3Array()
	for point in survey.path:
		path.append(Vector3(point[0], point[1], point[2]))
	car = Car.new(Monza.new(Road.new(path, survey.pit, survey)))
	car.assist.steering = 2
	car.assist.braking = 2
	sim = Race.new(car)
	rubber()
	grid()
	requests()
	lane()
	pedals()
	entry_queue()
	release()
	if "--plans" in OS.get_cmdline_user_args():
		strategies()
	print("Strategy • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))


func rubber():
	var length := car.track.length
	var soft := Stint.new(length, 10, "SOFT")
	var medium := Stint.new(length, 10, "MEDIUM")
	var hard := Stint.new(length, 10, "HARD")
	var normal := Stint.new(length, 53, "MEDIUM")
	var abuse := Stint.new(length, 10, "MEDIUM")
	check(soft.grip > medium.grip and medium.grip > hard.grip, "Starting grip order")
	check(
		(
			soft.estimate_laps() < medium.estimate_laps()
			and medium.estimate_laps() < hard.estimate_laps()
		),
		"Predicted life order"
	)
	for i in 120 * 20:
		for set_of_tyres in [soft, medium, hard, normal]:
			set_of_tyres.advance(Car.STEP, .45, 54., .08, .43, .0)
		abuse.advance(Car.STEP, .45, 54., .67, .79, .72)
	check(soft.wear > medium.wear and hard.wear < medium.wear, "Compound wear order")
	check(
		abuse.wear > medium.wear and abuse.state() == "HOT" and abuse.grip < medium.grip,
		"Hot sliding set"
	)
	check(is_equal_approx(medium.temperature, normal.temperature), "Accelerated temperature")
	check(is_equal_approx(medium.wear, 5.3 * normal.wear), "Ten-lap wear multiplier")
	var remaining := medium.wear
	for i in 120 * 40:
		medium.advance(Car.STEP, 0., 0., 1., 0., 0.)
	check(medium.wear == remaining and medium.state() == "COLD", "Stationary cooling")
	soft.advance(Car.STEP, length * 20., 50., 0., 0., 0.)
	check(soft.remaining == 0 and soft.grip > .4 and soft.grip < .8, "Spent set")
	soft.fit("HARD")
	check(soft.remaining == 100 and soft.state() == "COLD" and soft.distance == 0., "New tyres")
	var initial := soft.grip
	for i in 120 * 13:
		soft.advance(Car.STEP, .6, 72., .04, .48, 0.)
	check(soft.grip > initial and soft.temperature > 70., "Warm-up on the out lap")
	car.speed = 80.
	var braking := car.braking_distance(65.)
	car.tyres.condition = .72
	check(car.braking_distance(65.) > braking, "Brake advice ignores tyre grip")


func grid():
	var spec: Array = sim.course.grid.duplicate(true)
	# Relaxed retains the exact G49.2 schedules, including the early retirement.
	sim.select_rules(Race.Ruling.Level.RELAXED)
	check(Standings.new(sim.course.track).distances == [1, 3, 53], "Changed historical choices")
	for distance in sim.course.track.distances:
		sim.restart(distance)
		check(sim.board.distance == distance and sim.player.compound == "MEDIUM", "Default start")
		check(
			sim.pit.next_tyre == "HARD" and sim.pit.requested == 0 and sim.pit.visits.is_empty(),
			"Stop not optional"
		)
		check(sim.player.box == 322. and sim.pit.service_seconds == 2.72, "Ferrari pit survey")
		for driver in sim.rivals:
			check(driver.stint.wear_rate == (5.3 if distance == 10 else 1.), "Inconsistent AI wear")
			if distance <= 3:
				check(is_inf(driver.pit_start), "Short race scheduled AI stop")
			if distance == 10:
				for visit in driver.plan:
					check(
						visit.lap >= 3 and visit.lap <= 8 and visit.stationary <= 3400,
						"Sprint strategy"
					)
			if distance == 53:
				check(driver.plan == driver.spec.strategy, "Lost distance strategy")
	sim.restart(10)
	sim.choose_start("SOFT")
	sim.choose_next("MEDIUM")
	check(sim.player.compound == "SOFT" and car.tyres.condition > 1., "Start set not mounted")
	sim.pit.book(2)
	sim.advance(.125, Vector3.UP, false)
	sim.choose_start("HARD")
	check(sim.player.compound == "SOFT", "In-race set cheat")
	sim.restart(10)
	check(
		sim.player.compound == "SOFT" and sim.pit.next_tyre == "MEDIUM" and not sim.pit.requested,
		"Grid reset"
	)
	check(sim.course.grid == spec, "Simulated visits changed source data")
	sim.select_rules(Race.Ruling.Level.STANDARD)


func approach(rubber_name := "MEDIUM"):
	sim.restart(10)
	sim.choose_start(rubber_name)
	sim.choose_next("HARD")
	car.spawn(5280)
	car.tyres.condition = sim.player.stint.grip
	car.speed = 73.
	car.gear = 7
	car.lap.next = car.lap.gates.size() - 1
	car.lap.sector = 3
	sim.player.read_player(car)
	sim.pit.toggle()


func requests():
	sim.restart(1)
	check(not sim.pit.toggle() and not sim.pit.requested, "One-lap pit entry")
	approach()
	check(
		sim.pit.requested == 1 and not sim.pit.toggle() and is_inf(sim.player.pit_start),
		"Request not cancelled"
	)
	car.spawn(5350)
	sim.player.read_player(car)
	sim.pit.toggle()
	check(sim.pit.requested == 2 and not sim.pit.locked, "Late request not deferred")
	car.lap.number = 9
	sim.player.read_player(car)
	sim.pit.cancel()
	check(not sim.pit.toggle(), "Queued final-lap stop")
	approach()
	car.lap.next = 1
	for i in 48:
		sim.advance(.125, Vector3.UP, false)
	check(
		not sim.pit.in_lane and not sim.pit.requested and is_inf(car.speed_cap),
		"Missed gates still entered"
	)
	check(car.lap.number == 1 and sim.player.visits == 0, "Free lap")
	approach()
	for i in 10:
		sim.advance(.125, Vector3.UP, false)
	check(sim.pit.locked and not sim.pit.toggle(), "Committed call cancelled")
	sim.choose_next("SOFT")
	check(sim.pit.next_tyre == "HARD", "Changed committed set")
	var worn := sim.player.stint.wear
	var clock := car.running_time
	check(
		sim.recover() and car.running_time == clock and not sim.pit.requested,
		"Recovery during approach"
	)
	check(
		(
			worn > 0.
			and sim.player.stint.wear == worn
			and car.tyres.condition == sim.player.stint.grip
		),
		"Free tyres on recovery"
	)
	check(is_inf(car.speed_cap), "Recovery kept limiter")


func lane():
	var times := []
	for hz in [120, 24, 30, 60, 144]:
		approach()
		var pit := sim.pit
		var peak := 0.
		var jump := 0.
		var valid := true
		var held := false
		var best := 0.
		for i in hz * 55:
			var before := car.position
			sim.advance(1. / hz, Vector3.UP, false)
			if pit.limited:
				peak = maxf(peak, car.speed)
			if not pit.in_lane:
				if pit.visit and pit.visit.out_time > 0.:
					break
				continue
			jump = maxf(jump, car.position.distance_to(before) * hz)
			valid = valid and (not car.outside and not car.wrong_way and car.lap.valid)
			if sim.player.stopped:
				held = true
				best = maxf(best, absf(pit.index - sim.player.box))
				valid = valid and car.speed == 0. and car.throttle == 0. and car.lap.number == 2
		check(pit.visit and pit.visit.out_time > 0., "No exit at %d Hz" % hz)
		if not pit.visit:
			continue
		var visit := pit.visit
		var stationary := visit.release_time - visit.box_time
		check(valid and held and best < .001 and jump < 85., "Lane pose at %d Hz" % hz)
		check(peak > 22. and peak <= sim.course.limit + .0001, "Limit %.4f at %d Hz" % [peak, hz])
		check(
			stationary >= pit.service_seconds and stationary < pit.service_seconds + Car.STEP,
			"Service duration"
		)
		check(
			sim.player.visits == 1 and visit.fitted and sim.player.compound == "HARD", "Tyre change"
		)
		check(
			(
				car.lap.number == 2
				and car.lap.last_valid
				and car.lap.next == 0
				and sim.board.player.laps == 1
			),
			"Lost crossing"
		)
		check(
			is_equal_approx(car.running_time, car.lap.last_time + car.lap.elapsed),
			"Pit time removed"
		)
		check(
			not pit.locked and is_inf(car.speed_cap) and car.lateral > 2.9,
			"Lost right side of exit"
		)
		var stamps := [
			visit.in_time, visit.box_time, visit.release_time, visit.out_time, car.lap.last_time
		]
		if times.is_empty():
			times = stamps
		check(times == stamps, "Stop changed at %d Hz" % hz)
	print("Lane • 24, 30, 60, 120 and 144 Hz • ", times)


func until_index(j: float) -> bool:
	for i in range(120 * 23):
		sim.advance(Car.STEP, Vector3.UP, false)
		if sim.pit.in_lane and sim.pit.index >= j - .000001:
			return true
	return false


func pedals():
	approach()
	check(until_index(175.), "Missed limiter")
	# A press shorter than a simulation tick cuts power immediately.
	sim.advance(Car.STEP * .25, BRAKE, false)
	sim.advance(Car.STEP * .75, Vector3.UP, false)
	check(car.manual_brake and car.brake > 0. and car.throttle == 0., "Pit brake tap lost")
	for i in 18:
		sim.advance(.125, BRAKE, false)
	var at := car.position
	for i in 10:
		sim.advance(.125, Vector3.ZERO, false)
	check(
		car.speed == 0. and car.position == at and sim.pit.index < 220., "Forced throttle in lane"
	)
	check(not sim.recover() and car.position == at, "Recovery skipped pit")
	check(until_index(sim.player.box), "Lever did not return")
	for i in 26:
		sim.advance(.125, BRAKE, false)
	check(sim.player.stopped and sim.pit.clear_to_go and car.speed == 0., "Crept with brake held")
	check(sim.player.stint.wear == 0. and sim.player.visits == 1, "Carried wear across service")
	for i in 8:
		sim.advance(.125, Vector3.ZERO, false)
	check(sim.player.stopped and not sim.pit.visit.release_time, "Idle released car")
	sim.advance(.125, Vector3.UP, false)
	check(
		not sim.player.stopped and car.throttle < 1. and sim.player.visits == 1,
		"Brake return in box"
	)
	sim.restart(10)
	check(
		not sim.pit.in_lane and not sim.pit.requested and not sim.pit.visit and car.lap.number == 1,
		"Restart in lane"
	)


func alongside(entry: Entry, j: float, speed: float):
	entry.pit_start = sim.course.track.pit_in
	entry.row.progress = entry.pit_start + j * sim.course.span / (sim.course.pit.size() - 1)
	entry.row.pit = true
	entry.speed = speed
	entry.box = 462.
	entry.entry_lane = 0.
	sim.course.sample(entry)


func entry_queue():
	# A rival five metres ahead on a different line has space on the
	# straight, but both lines feed the same narrow guided entry.
	approach()
	var player := sim.player
	var other := sim.rivals[0]
	player.row.progress = sim.course.track.pit_in - 100.
	other.row.progress = player.row.progress + 5.
	other.lane = 3.3
	other.speed = 55.
	other.pit_start = sim.course.track.pit_in
	sim.course.sample(player)
	sim.course.sample(other)
	sim.traffic.plan(sim.cars, sim.time)
	check(player.limit < other.speed and other.limit > player.limit, "Merged side by side")
	other.pit_start = INF
	sim.traffic.plan(sim.cars, sim.time)
	check(player.limit == 100., "Queued behind a car staying out")


func release():
	approach()
	sim.choose_next("MEDIUM")
	check(until_index(sim.player.box), "No bay arrival")
	for i in 24:
		sim.advance(.125, BRAKE, false)
	var rival := sim.cars[9]
	check(sim.pit.clear_to_go and sim.player.visits == 1, "Expected green lamp")
	alongside(rival, sim.player.box - 23., sim.course.limit)
	sim.traffic.plan(sim.cars, sim.time)
	check(sim.player.held and not sim.pit.clear_to_go, "Fast lane conflict missed")
	var start := car.running_time
	var penetration := 0.
	for i in range(120 * 6):
		sim.advance(Car.STEP, Vector3.UP, false)
		penetration = maxf(penetration, Contact.overlap(sim.player, rival).z)
	check(
		sim.pit.visit.release_time > start + 1. and not sim.player.stopped,
		"Unsafe or missing release"
	)
	check(penetration == 0. and sim.contact.count == 0, "Contact during hold")
	check(
		sim.player.visits == 1 and sim.player.compound == "MEDIUM", "Same-compound service repeated"
	)
	# A following car queued for the exact bay cannot cause a mutual hold.
	approach()
	check(until_index(sim.player.box), "No bay for queue")
	rival = sim.cars[9]
	alongside(rival, sim.player.box - 7., 0.)
	rival.box = sim.player.box
	sim.course.sample(rival)
	sim.traffic.plan(sim.cars, sim.time)
	check(not sim.player.held and rival.limit < 4., "Queue deadlock")
	# Both Ferraris can service on the same lap when rain starts. The
	# teammate from the neighbouring mark is waiting to rejoin behind us.
	rival.box = sim.player.box - 8.
	rival.visits = rival.stop_index + 1
	sim.course.sample(rival)
	sim.traffic.plan(sim.cars, sim.time)
	check(not sim.player.held and rival.limit < 4., "Blocked by a serviced teammate")
	# A fast right-side pass must get priority before the blend line.
	alongside(sim.player, 816., 56.)
	rival.row.pit = false
	rival.row.progress = sim.player.row.progress - 24.
	rival.speed = 83.
	rival.lane = 2.6
	sim.course.sample(rival)
	sim.traffic.plan(sim.cars, sim.time)
	check(sim.player.limit < sim.player.speed, "Did not yield at exit")


func strategies():
	var stay := finish("MEDIUM", {})
	var one := finish("MEDIUM", {4: "HARD"})
	var reverse := finish("HARD", {6: "MEDIUM"})
	var two := finish("SOFT", {2: "MEDIUM", 6: "HARD"})
	check(one < stay and reverse < stay and two < stay, "No benefit to changing tyres")


func finish(initial: String, stops: Dictionary) -> int:
	sim.restart(10)
	sim.choose_start(initial)
	var jobs := stops.duplicate()
	var max_depth := 0.
	for frame in range(1200 * 30):
		var lap := car.lap.number
		if jobs.has(lap) and not sim.pit.in_lane:
			sim.choose_next(jobs[lap])
			sim.pit.book(lap)
			jobs.erase(lap)
		sim.advance(1. / 30., Vector3.UP, false)
		var pairs := sim.traffic.pairs
		for i in range(0, pairs.size(), 2):
			if pairs[i].on_track and pairs[i + 1].on_track:
				max_depth = maxf(max_depth, Contact.overlap(pairs[i], pairs[i + 1]).z)
		if car.stopped or sim.player.row.done:
			break
	sim.complete(120 * 180)
	var b := sim.board
	check(b.classified == 20 and sim.finished and b.player.laps == 10, "Incomplete Club race")
	check(b.invalid_laps == 0 and max_depth < .025, "Strategy contact or invalid lap")
	check(sim.player.visits == stops.size() and jobs.is_empty(), "Lost pit call")
	check(b.order[b.position - 1] == b.player and b.player.end_ms > 0, "Player classification")
	for driver in sim.rivals:
		check(driver.visits == driver.plan.size(), "Lost AI visit for " + driver.row.code)
	print(
		"10 laps • ",
		initial,
		" ",
		stops,
		" • ",
		b.player.end_ms,
		" ms • P",
		b.position,
		" • ",
		sim.player.visits,
		" stops"
	)
	return b.player.end_ms
