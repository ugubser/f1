extends "racing.gd"
## Deterministic local weather. Compare the same patch of road with different
## tyre choices. --weather preset pace laps [stay] runs a complete exercise.
## Add --drill 1/2/3 to combine it with a lap-one incident.
const Weather = preload("res://drive/racing/weather.gd")
const Stint = preload("res://drive/racing/stint.gd")
const Cue = preload("res://drive/brake_cue.gd")
const PHASE = Simulation.Director.Phase
const DRILL = Simulation.Director.Drill
const MODE = Weather.Mode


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
	if "--weather" in args:
		var n := args.find("--weather") + 1
		if "--drill" in args:
			sim.control.drill = int(args[args.find("--drill") + 1])
		exercise(int(args[n]), int(args[n + 1]), int(args[n + 2]), "stay" in args)
	else:
		stages()
		drainage()
		braking()
		corner()
		grid()
		suspension()
		repeatability()
	print("Weather • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))


func stages():
	var sky := Weather.new(MODE.SHOWERS, 10, track.widths)
	check(sky.forecast(.299) == 0., "Rain before lap four")
	check(is_equal_approx(sky.forecast(.4), .44), "Missing intermediate window")
	check(sky.forecast(.6) > .8, "Missing downpour")
	check(sky.forecast(.701) == 0., "Shower did not pass")
	for tick in range(0, 401 * 120, 6):
		sky.update(tick, tick * track.length / 12000., [])
	check(sky.surface.mean > .38 and sky.danger() == 0, "Ordinary rainfall called race control")
	var depth := sky.surface.mean
	for tick in range(401 * 120, 590 * 120, 6):
		sky.update(tick, tick * track.length / 12000., [])
	check(sky.danger() == 1 and sky.surface.mean > depth, "No warning for standing water")
	sky.update(710 * 120, track.length * 7.1, [])
	check(sky.rain == 0. and sky.surface.mean > .6, "Road dried as soon as the rain stopped")
	check(sky.status() == "Drying", "Missing drying forecast")
	var fog := Weather.new(MODE.FOG, 3, track.widths)
	check(fog.fog > .6 and not fog.wet and not fog.danger(), "Mist changed grip")
	fog.update(0, track.length * 3., [])
	check(fog.fog < .05 and not fog.rain, "Fog failed to lift")


func drainage():
	var road := Weather.Water.new(track.widths, .82)
	var edge := road.sample(0., 4.)
	var line := road.sample(0., 0.)
	for i in 120:
		road.sweep(0., 0., 0.)
	check(road.sample(0., 0.) == line, "A parked car dried the track")
	for car_index in 12:
		for step in range(-10, 11):
			road.sweep(fposmod(step * 2.5, track.length), 0., 2.5)
	check(road.sample(0., 0.) < line * .4, "Traffic did not displace film")
	check(road.sample(0., 4.) == edge, "Tyre sweep dried a different lane")
	var wrap := road.sample(track.length - .001, 0.)
	check(absf(wrap - road.sample(.001, 0.)) < .001, "Discontinuity at stripe")
	for s in [0., 110., 2123., 3230., 4699.]:
		check(road.sample(s, 0.) < road.sample(s, track.widths[int(s)]), "Crossfall not draining")
	var before := road.sample(0., 0.)
	road.fall(.9, 15.)
	check(road.sample(0., 0.) > before, "Racing line never refilled")
	road.fall(0., 75.)
	check(road.sample(0., 4.) > 0. and road.sample(0., 4.) < edge, "Road not draining")


func brake_run(rubber: String, amount: float) -> float:
	var tyres := Stint.new(track.length, 10, rubber)
	car.rolling_start(310, 252.)
	car.assist.braking = 0
	for i in 1600:
		tyres.contact_patch(amount, car.speed)
		tyres.apply_patch(car.tyres)
		car.advance(Car.STEP, Vector3(0., 1., 1.))
		if car.speed < .01:
			break
	check(car.manual_brake and car.throttle == 0. and not car.stopped, "Wet brake override")
	car.assist.braking = 2
	return car.distance


func braking():
	var dry := brake_run("MEDIUM", 0.)
	var slick := brake_run("MEDIUM", .45)
	var inter := brake_run("INTERMEDIATE", .45)
	var wet := brake_run("WET", .88)
	var deep := brake_run("INTERMEDIATE", .88)
	check(dry < inter and inter + 25. < slick, "Intermediate crossover")
	check(wet < deep and inter < brake_run("WET", .45), "Full wet crossover")
	print(
		(
			"252 km/h to rest • dry %.1f m • rain slick %.1f m • inter %.1f m • standing water %.1f m"
			% [dry, slick, inter, wet]
		)
	)
	var green := Stint.new(track.length, 10, "INTERMEDIATE")
	var blue := Stint.new(track.length, 10, "WET")
	var hot := Stint.new(track.length, 10, "INTERMEDIATE")
	green.contact_patch(.86, 83.)
	blue.contact_patch(.86, 83.)
	check(
		green.aquaplaning > .54 and blue.aquaplaning < green.aquaplaning * .4, "No tread protection"
	)
	green.contact_patch(.86, 20.)
	check(green.aquaplaning == 0., "Lift did not restore contact")
	green.contact_patch(.43, 55.)
	for i in 120 * 40:
		green.advance(Car.STEP, .44, 55., .2, .4, .04)
		hot.advance(Car.STEP, .44, 55., .2, .4, .04)
	check(hot.wear > 2. * green.wear and hot.temperature > green.temperature, "Dry tread penalty")


func chicane(rubber: String, film: float, aid: int) -> float:
	var cue := Cue.new()
	var tyre := Stint.new(track.length, 10, rubber)
	car.assist.braking = aid
	car.rolling_start(415, 252.)
	# React to the actual button prompts after 233 ms with the lever open.
	var delayed := []
	delayed.resize(28)
	delayed.fill(false)
	var first := 0.
	var presses := 0
	var held := false
	var maximum := 0.
	var cut := true
	for i in 120 * 24:
		tyre.contact_patch(film, car.speed)
		tyre.apply_patch(car.tyres)
		cue.update(car)
		if not first and cue.stage in [Cue.Stage.BRAKE, Cue.Stage.AUTO]:
			first = cue.distance
		delayed.append(cue.stage in [Cue.Stage.BRAKE, Cue.Stage.HOLD])
		var down: bool = delayed.pop_front()
		presses += int(down and not held)
		held = down
		car.advance(Car.STEP, Vector3(0., 1., float(down)))
		if down:
			cut = cut and car.manual_brake and not car.throttle
		maximum = maxf(maximum, absf(car.lateral))
		if car.stopped or car.station > 1030.:
			break
	check(not car.stopped and car.station > 1030. and first > 100., "Missed Rettifilo " + rubber)
	if aid:
		check(maximum < 1.5 and not presses, "Guided line left the chicane")
	else:
		check(presses == 2 and cut and car.throttle > .0, "Brake prompts " + rubber)
	return first


func corner():
	var slick := chicane("MEDIUM", .45, 0)
	var inter := chicane("INTERMEDIATE", .45, 0)
	var blue := chicane("WET", .86, 0)
	check(slick > blue and blue > inter, "Grip did not change manual cues")
	var dry := chicane("MEDIUM", .0, 2)
	var rain := chicane("INTERMEDIATE", .45, 2)
	var storm := chicane("WET", .86, 2)
	check(rain > dry and storm > rain, "No early braking in the rain")
	print("First auto brake • dry %.1f m • rain %.1f m • storm %.1f m" % [dry, rain, storm])


func grid():
	var source := sim.course.grid.duplicate(true)
	sim.restart(10)
	sim.choose_start("WET")
	check(sim.player.compound == "MEDIUM" and not sim.weather.wet, "Rain sets on dry grid")
	sim.select_weather(MODE.SHOWERS)
	check(sim.pit.next_tyre == "INTERMEDIATE" and sim.pit.suggested_lap() == 4, "Shower plan")
	sim.pit.book(4)
	check(sim.player.row.ruling.need_change, "Booking counted as service")
	sim.player.fit("INTERMEDIATE")
	check(not sim.player.row.ruling.need_change, "Fitted intermediate not counted")
	sim.select_weather(MODE.RAIN)
	for driver in sim.cars:
		check(driver.compound == "INTERMEDIATE" and not driver.row.ruling.need_change, "Rain grid")
		check(driver.stint.water > .25 and driver.stint.grip < .96, "Missing wet surface")
	sim.select_weather(MODE.STORM)
	sim.choose_start("MEDIUM")
	check(sim.player.row.ruling.need_change, "Wet start selection leaked")
	sim.choose_start("WET")
	check(not sim.player.row.ruling.need_change, "Wet tyre exemption")
	sim.advance(.125, POWER, false)
	sim.select_weather(MODE.DRY)
	check(sim.weather.mode == MODE.STORM, "Changed weather after lights")
	sim.restart(10)
	check(
		not sim.weather.interrupted and not sim.pit.requested, "Restart retained flags or booking"
	)
	sim.select_weather(MODE.DRY)
	check(sim.course.grid == source and car.tyres.condition == 1., "Polluted dry field")
	check(car.tyres.water_drag == 0. and sim.strategy == null, "Wet resistance or strategy leaked")


func suspension():
	sim.select_weather(MODE.STORM)
	var d := sim.control
	var sky := sim.weather
	sky.progress = .42
	sky.conditions()
	d.visibility(120., sim.time)
	check(d.phase == PHASE.STOPPING and d.storm_hold, "No stoppage for visibility")
	sim.advance(.125, Vector3.ZERO, false)
	check(d.suspended, "No suspension")
	var before := [sim.time, car.lap.elapsed, sim.player.stint.temperature, sim.player.stint.wear]
	var wet := sky.surface.mean
	for i in 55:
		sim.advance(.125, POWER, false)
	check(
		(
			d.suspended
			and (
				before
				== [sim.time, car.lap.elapsed, sim.player.stint.temperature, sim.player.stint.wear]
			)
		),
		"Racing under red"
	)
	check(sky.rain < .4 and sky.surface.mean < wet and sky.fog < .4, "Unsafe restart")
	var current := sky.surface.sample(sim.player.station, sim.player.lane)
	check(is_equal_approx(sim.player.stint.water, current), "Stale water under red")
	sim.advance(.125, Vector3(0., 1., 1.), false)
	check(d.convoy and not d.storm_hold and car.speed == 0., "Brake ignored during restart")
	check(sky.danger() == 0, "Storm repeated")


func repeatability():
	var expected := []
	for hz in [24, 30, 60, 120, 144]:
		sim.restart(1)
		sim.select_weather(MODE.SHOWERS)
		for i in 43 * hz:
			sim.advance(1. / hz, POWER, false)
		var state := [
			sim.tick, car.position, car.speed, sim.player.stint.grip, sim.weather.surface.water
		]
		if not expected:
			expected = state
		check(sim.weather.surface.mean > .005 and state == expected, "Weather at %d Hz" % hz)


func exercise(mode: int, level: int, laps: int, stay: bool):
	var drill := sim.control.drill
	sim.course.set_level(car, level)
	sim.restart(laps)
	sim.select_weather(mode)
	if not sim.weather.wet and laps > 3 and not stay:
		sim.pit.book(sim.pit.suggested_lap())
	var high := 0.
	var depth := 0.
	var closest := INF
	var previous := 0
	var red := 0
	var storm := 0
	var start := sim.course.grid.duplicate(true)
	var moves := []
	var stalled := 0
	for i in 120 * (laps * 190 + 340):
		if sim.player.row.done:
			sim.complete(1)
		else:
			sim.advance(Car.STEP, POWER, false)
		if car.stopped or sim.finished:
			break
		var d := sim.control
		if d.suspended:
			if d.storm_hold:
				storm += 1
			else:
				red += 1
		if i % 6:
			continue
		var speed := car.speed
		if speed == 0. and not d.suspended and not sim.player.row.done:
			stalled += 1
		else:
			stalled = 0
		if stalled > 20 * 60:
			check(false, "Unable to leave pit or restart")
			break
		if not stay and sim.strategy and sim.strategy.advice and not sim.pit.requested:
			if sim.accept_advice():
				moves.append([sim.pit.requested, sim.pit.next_tyre])
		if d.escort.visible and not d.escort.parked:
			var escort := Monza.flat(d.escort.pose().origin)
			for e in sim.cars:
				if e.on_track:
					closest = minf(closest, e.position.distance_to(escort))
		for k in range(0, sim.traffic.pairs.size(), 2):
			var a := sim.traffic.pairs[k]
			var b := sim.traffic.pairs[k + 1]
			if a.on_track and b.on_track:
				depth = maxf(depth, Contact.overlap(a, b).z)
		if sim.weather.wet:
			high = maxf(high, sim.weather.surface.peak)
		if sim.contact.count != previous:
			previous = sim.contact.count
			check(not sim.pit.in_lane, "Collision in guided pit lane")
	check(sim.finished and sim.board.classified == 20 and not car.stopped, "Race incomplete")
	check(depth < .025 and closest > 4., "Queue overlap or escort collision")
	check(start == sim.course.grid, "Weather mutated recorded strategy")
	check(sim.board.invalid_laps == 0, "Guided lap invalid")
	check(sim.control.rehearsed == (drill != DRILL.OFF), "Lost the selected flag drill")
	var hold := Simulation.Director.HOLD_TICKS
	check(red == hold * int(drill == DRILL.SUSPEND), "Wrong incident suspension time")
	check(storm == hold * int(mode == MODE.STORM), "Wrong weather suspension time")
	var stops := 0
	for e in sim.rivals:
		stops += e.visits
		check(not e.row.ruling.disqualified, "Missing tyre change " + e.row.code)
		check(e.row.done and e.row.end_ms >= sim.board.chequered_ms, "Classification " + e.row.code)
	if mode == MODE.SHOWERS and laps == 10:
		check(sim.weather.interrupted and high > .78, "Weather intervention")
		check(sim.weather.surface.mean < .10 and sim.weather.rain == 0., "Track not drying")
		if level == 0 and not stay:
			check(moves == [[4, "INTERMEDIATE"], [6, "WET"], [8, "SOFT"]], "Wrong tyre windows")
			if drill == DRILL.OFF:
				check(sim.contact.count == 0, "Contact in Club exercise")
			check(stops > 25 and stops < 57, "No strategic variation")
	if mode == MODE.STORM:
		check(sim.weather.interrupted and sim.weather.clearing == 1., "Storm never cleared")
	if mode in [MODE.FOG, MODE.RAIN]:
		check(not sim.weather.interrupted, "Unnecessary weather caution")
	var expected_dsq := stay and laps >= 10 and sim.start_tyre in Stint.SLICKS
	check(sim.player.row.ruling.disqualified == expected_dsq, "Wrong player tyre rule")
	print(
		Weather.NAMES[mode],
		" • ",
		laps,
		" laps • ",
		Course.LEVELS[level],
		" • P",
		sim.board.position,
		" • ",
		sim.board.player.end_ms,
		" ms • ",
		stops,
		" rival stops • ",
		moves
	)
	print("Peak %.2f • overlap %.5f m • safety car %.2f m" % [high, depth, closest])
	print(sim.control.history)
