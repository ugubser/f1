extends "street_racing.gd"
## Run every playable car through the same inputs. The test deliberately
## observes forces and braking distances as well as the setup screen data.
const CarSpec = Race.CarSpec
const Mode = CarSpec.Mode
const Plan = preload("res://drive/single_race.gd")
const Calendar = Plan.Championship.Calendar
const Stats = preload("res://drive/garage_stats.gd")
const Timing = Stats.Timing
var calendar := Calendar.new()


func _initialize():
	check(CarSpec.CHOICES == [Mode.TEAMS, Mode.EQUAL], "Only new choices in Start")
	check(CarSpec.book.year == Calendar.YEAR and CarSpec.book.counts.rounds == 24, "Source season")
	check(CarSpec.book.drivers.size() == calendar.numbers.size(), "Missing reserve driver")
	check(Stats.percent(-.003) == "0.00%" and Stats.percent(.001) == "0.00%", "Rounded zero")
	check(Stats.percent(-.012) == "-0.01%" and Stats.percent(.016) == "+0.02%", "Signed changes")
	var variants := {}
	var compare := "--races" in OS.get_cmdline_user_args()
	var totals := [0, 0, 0]
	for i in Calendar.SESSIONS.size():
		var id: int = Calendar.SESSIONS[i]
		var survey := V.survey(id)
		var path := PackedVector3Array()
		for point in survey.path:
			path.append(Vector3(point[0], point[1], point[2]))
		track = Catalog.create(id, Road.new(path, survey.pit, survey))
		if compare:
			for level in 3:
				for mode in [Mode.LEGACY, Mode.TEAMS, Mode.EQUAL]:
					totals[mode] += traffic_run(mode, level)
		car = Car.new(track)
		check(not car.tune.chassis and car.tune.mode == Mode.EQUAL, "Solo handling")
		var reference := measure()
		field(i, reference, variants)
		if id == 9590:
			physics()
			locked_weekend()
	if compare:
		for mode in [Mode.LEGACY, Mode.TEAMS, Mode.EQUAL]:
			print("Field contacts • ", CarSpec.NAMES[mode], " • ", totals[mode])
	for chassis in variants:
		check(variants[chassis].size() > 1, "Identical team everywhere " + chassis)
	print(
		(
			"Performance • %d circuits • %d drivers • %d checks • %d failures"
			% [Calendar.SESSIONS.size(), calendar.numbers.size(), checks, failures]
		)
	)
	quit(int(failures > 0))


func traffic_run(mode: int, level: int) -> int:
	# Same seat, assists and traffic-braking policy across all three fields.
	# Count collisions between rivals too. A pass attempt is not a place gained.
	var label := "%s • %s • %s" % [track.title, Race.Course.LEVELS[level], CarSpec.NAMES[mode]]
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 1 if level == 1 else 2
	sim = Race.new(car, 16, 3)
	sim.select_performance(mode)
	sim.course.set_level(car, level)
	var input := Vector3.UP
	for step in 10700:
		if sim.player.row.done or car.stopped:
			break
		input.z = brake_for_traffic()
		sim.advance(.1, input, false)
	check(sim.player.row.done and not car.stopped, label + " failed to reach the flag")
	sim.complete(320 * 120)
	check(
		sim.finished and sim.board.classified == track.roster.grid.size(),
		label + " incomplete classification"
	)
	check(sim.performance == mode and sim.course.level == level, label + " settings")
	print(
		(
			"%s • P%d • %d ms • %d player contacts • %d rival contacts"
			% [
				label,
				sim.board.position,
				sim.player.row.end_ms,
				sim.contact.count,
				sim.contact.rival_hits
			]
		)
	)
	return sim.contact.count + sim.contact.rival_hits


func setup(t: CarSpec) -> Array:
	return [t.power, t.drag, t.straight, t.corner, t.braking]


func measure() -> Array:
	car.rolling_start(450, 240.)
	car.throttle = 1.
	var pull := car.acceleration(0.)
	car.throttle = 0.
	car.brake = 1.
	var braking := car.acceleration(0.)
	var dry := car.braking_distance(65.)
	car.tyres.condition = .62
	car.tyres.water_drag = .45
	var wet := car.braking_distance(65.)
	car.tyres.forces(car.speed, .032, 0., 0., Car.STEP)
	var yaw := car.tyres.yaw_rate
	check(wet > dry and pull > 0. and braking < 0. and yaw > 0., "Invalid response")
	return [pull, braking, dry, wet, yaw]


func field(i: int, reference: Array, variants: Dictionary):
	var measurements := {}
	var times := {}
	for n in calendar.numbers:
		track.roster = calendar.lineup(i, n)
		var plan := Plan.new(track.roster, n)
		var team: String = track.roster.drivers[n].chassis
		var label := "%s #%d" % [track.title, n]
		sim = Race.new(car, n, 3)
		var driver := sim.player
		check(plan.performance == Mode.TEAMS and sim.performance == Mode.TEAMS, label + " default")
		check(
			car.tune == driver.tune and car.tune.chassis == team and driver.pace == 1.,
			label + " seat"
		)
		var profile := setup(car.tune)
		check(profile.all(func(x): return x > .9 and x < 1.1), label + " tuning range")
		var measured := measure()
		check(measured != reference, label + " neutral handling")
		if measurements.has(team):
			check(measurements[team] == measured, label + " changed physics with driver")
		else:
			measurements[team] = measured
			if not variants.has(team):
				variants[team] = []
			if profile not in variants[team]:
				variants[team].append(profile)
			for level in 3:
				plan.pace = level
				for soft in [false, true]:
					var ms := Timing.reference_ms(track.id, team, Mode.TEAMS, level, soft)
					var neutral := Timing.reference_ms(track.id, team, Mode.EQUAL, level, soft)
					check(absf(float(ms) / neutral - 1.) < .035, label + " benchmark gap")
					if soft:
						check(
							Stats.lap(plan, team) == ms and Stats.lap(plan) == neutral,
							label + " garage"
						)
			times[Stats.lap(plan, team)] = true
		var other := sim.rivals[0]
		var gain := other.pace
		check(
			gain == 1. + CarSpec.driver_gain(other.number) and absf(gain - 1.) <= .0045,
			label + " driver form"
		)
		for rival in sim.rivals:
			if rival.spec.chassis == team:
				check(setup(rival.tune) == profile, label + " different cars in one garage")
		sim.select_performance(Mode.EQUAL)
		check(
			sim.cars.all(func(e): return setup(e.tune) == [1., 1., 1., 1., 1.]),
			label + " equal field"
		)
		check(driver.pace == 1. and other.pace == gain, label + " driver form changed in Equal")
		check(measure() == reference, label + " performance leak into Equal")
		sim.restart(3)
		check(
			car.tune == sim.player.tune and car.tune.mode == Mode.EQUAL and car.wake == 0.,
			label + " restart"
		)
		sim.advance(Car.STEP, Vector3.UP, false)
		sim.select_performance(Mode.TEAMS)
		check(
			sim.performance == Mode.EQUAL and car.tune.mode == Mode.EQUAL,
			label + " switched after lights"
		)
	check(measurements.size() == 10 and times.size() >= 8, track.title + " indistinct teams")


func physics():
	track.roster = calendar.events[calendar.sessions.find(track.id)]
	sim = Race.new(car, 4, 3)
	var mclaren := car.tune
	var sauber := CarSpec.new(track.id, track.roster.drivers[77].chassis, Mode.TEAMS)
	var fast := measure()
	car.tune = sauber
	var slow := measure()
	check(fast[0] > slow[0], "Unexpected acceleration at Monza")
	check(fast[2] < slow[2] and fast[3] < slow[3], "Wrong dry or wet brake estimate")
	check(fast[4] > slow[4], "Higher grip did not tighten the turn")
	var rival := sim.rivals[0]
	rival.requested = 92.
	rival.speed = 55.
	rival.tune = mclaren
	rival.accelerate(.1, 1.)
	var higher := rival.speed
	rival.speed = 55.
	rival.tune = sauber
	rival.accelerate(.1, 1.)
	check(rival.speed < higher, "AI failed to apply team power and drag")
	sim.select_performance(Mode.LEGACY)
	for entry in sim.cars:
		check(entry.pace == track.pace_ms / entry.spec.median, "Historical campaign AI")
	sim.restart(3)
	check(
		car.tune.mode == Mode.LEGACY and setup(car.tune) == [1., 1., 1., 1., 1.],
		"Historical campaign player"
	)


func locked_weekend():
	var w := Plan.Weekend.new(track.roster, 16, 1, 0, 1, 0, Mode.EQUAL)
	check(
		w.accept({"stage": "FP1", "kind": "skip"}) and w.accept({"stage": "Q1", "kind": "grid"}),
		"Monza weekend setup"
	)
	var plan := Plan.new(track.roster)
	plan.enter_weekend(w)
	track.roster = plan.roster
	sim = Race.new(car, 16, plan.laps)
	check(not w.matches(sim), "Weekend accepted wrong cars")
	plan.apply(sim)
	check(w.matches(sim), "Weekend rejected equal cars")
