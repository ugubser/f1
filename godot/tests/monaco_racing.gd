extends "street_racing.gd"
## Interactive Monaco races from lights to classification using the production
## solver. --full LEVEL [--weather MODE] runs all 78 laps. --matrix adds
## shorter races with weather and flag drills.
const Monaco = preload("res://drive/monaco.gd")


func _initialize():
	var survey := V.survey(V.MONACO)
	var path := PackedVector3Array()
	for point in survey.path:
		path.append(Vector3(point[0], point[1], point[2]))
	track = Monaco.new(Road.new(path, survey.pit, survey))
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 2
	sim = Race.new(car)
	var args := OS.get_cmdline_user_args()
	if "--full" in args:
		var level := int(args[args.find("--full") + 1])
		var sky := int(args[args.find("--weather") + 1]) if "--weather" in args else MODE.DRY
		car.assist.braking = 1 if level == 1 else 2
		race(78, level, 33 if sky in [MODE.DRY, MODE.FOG] else 0, sky)
	elif "--matrix" in args:
		tunnel_sweep(false)
		tunnel_sweep(true)
		race(3, 0, 1, MODE.DRY, DRILL.VIRTUAL)
		race(3, 0, 1, MODE.DRY, DRILL.ESCORT)
		race(3, 0, 1, MODE.DRY, DRILL.SUSPEND)
		race(3, 1, 1, MODE.RAIN)
		race(3, 1, 1, MODE.STORM)
		race(1, 2, 0, MODE.FOG)
		race(10, 0, 0, MODE.SHOWERS)
		race(10, 0, 4)
	else:
		layout()
		road_and_rain()
		tunnel_caution()
		blocked_straight()
		pit_contact()
		pit_fork()
		grid_recovery()
		start_rates()
		race(1, 2, 0)
		race(3, 0, 1)
	print("Monaco Interactive • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))


func layout():
	var garages := {}
	var inferred := []
	check(sim.board.position == 1 and sim.rivals.size() == 19, "Original pole and grid")
	check(sim.course.track.distances == [1, 3, 10, 78], "Interactive formats")
	for i in sim.cars.size():
		var entry := sim.cars[i]
		check(entry.row == sim.board.order[i], "Grid order at %d" % i)
		check(absf(entry.row.progress + 35. + 8. * i) < .1, "Grid behind timing stripe")
		check(absf(entry.lane - (3.05 if i % 2 == 0 else -3.05)) < .1, "Lane at %d" % i)
		check(
			not track.contact(entry.position, entry.axis, entry.station, entry.lane).z, "Grid wall"
		)
		var bay: int = entry.spec.strategy[0].bay
		var team: String = entry.spec.chassis
		check(garages.get(team, bay) == bay, "Teammates on different aprons")
		garages[team] = bay
		if entry.spec.get("estimatedPace", false):
			inferred.append(entry.number)
	inferred.sort()
	check(inferred == [11, 20, 27, 31], "Unexpected non-returning driver")
	check(garages.size() == 10 and sim.player.box == 189, "Wrong Ferrari garage")
	for laps in track.distances:
		sim.restart(laps)
		var compressed: bool = laps == 10
		for entry in sim.cars:
			check(entry.stint.wear_rate == (7.8 if compressed else 1.), "Wrong wear")
			check(entry.row.ruling.compulsory == (laps >= 10), "Wrong tyre rule")
			if entry.human:
				continue
			if laps < 10:
				check(is_inf(entry.pit_start), "Forced stop in short race")
				continue
			var stop := entry.plan[0] as Dictionary
			check(stop.compound != entry.compound and stop.lap < laps, "Illegal rival stop")
			check(entry.pit_start == (stop.lap - 1) * track.length + track.pit_in, "Wrong stop lap")
			if compressed:
				check(stop.lap >= 3 and stop.lap <= 7, "Uncompressed rival plan")


func road_and_rain():
	var lane := track.pit_path
	check(lane.last == 671 and absf(lane.length - 576.7) < .2, "Pit odometer")
	check(absf(lane.stripe - 362.15) < .1 and lane.span == 610., "Pit reference line")
	lane_checks()
	var sky := Weather.new(MODE.RAIN, 3, track.widths, track.tunnel)
	for n in 3:
		sky.surface.fall(1., 12.)
		for i in range(1445, 1827):
			check(sky.rain_at(i) == 0. and sky.surface.sample(i, -2.) == 0., "Wet tunnel")
		for i in [1300., 1410., 1860., 1980.]:
			check(sky.rain_at(i) > .2 and sky.surface.sample(i, 1.) > .2, "Missing wet apron")


func tunnel_sweep(red: bool):
	# Sweep the entire bend with a single car. Update the flag limit
	# at the same 20 Hz as the director in a full race.
	sim.restart(3)
	if red:
		sim.control.transition(Director.Phase.STOPPING, 0.)
	else:
		sim.control.warn(1900., Director.Phase.SAFETY, 0.)
	car.assist.braking = 1
	for grip in [.55, .70, .81, .95, 1.]:
		for start in range(1600, 1722, 2):
			car.rolling_start(1465, 145.)
			car.tyres.condition = grip
			var worst := 0.
			for tick in 2400:
				if tick % 6 == 0 and car.station >= start:
					sim.player.read_player(car)
					car.flag_cap = sim.control.speed_for(sim.player, car.running_time)
				car.advance(Car.STEP, Vector3.UP)
				worst = maxf(worst, absf(car.lateral))
				if car.stopped or car.impact_time or car.station >= 1850. or car.speed == 0.:
					break
			var finished := car.speed == 0. and not car.stopped if red else car.station >= 1850.
			check(
				finished and worst < 1. and not car.impact_time and is_finite(car.flag_cap),
				"Tunnel at %d, grip %.2f, red %s, peak %.3f m" % [start, grip, red, worst]
			)
	car.assist.braking = 2


func tunnel_caution():
	# A yellow in the tunnel on worn intermediates used to consume all
	# the grip with automatic braking, pushing the player into the wall.
	car.assist.braking = 1
	for condition in [.55, .70, .81, 1.]:
		sim.restart(3)
		car.rolling_start(1465, 145.)
		var worst := 0.
		var entry := 0.
		var braking := 0.
		for i in 1800:
			if car.station >= 1632. and not entry:
				entry = car.speed
				sim.control.warn(1892., Director.Phase.SAFETY, sim.time)
			car.tyres.condition = condition
			sim.advance(Car.STEP, Vector3.UP, false)
			worst = maxf(worst, absf(car.lateral))
			if sim.player.protected:
				braking = maxf(braking, car.brake)
			if car.stopped or car.station >= 1715.:
				break
		check(car.station >= 1715. and worst < 1., "Lost line on yellow at grip %.2f" % condition)
		check(braking > .2 and car.speed < .8 * entry, "No effective caution braking")
		check(is_inf(car.flag_cap), "Temporary cap leaked after a tick")
	# On lap 31 of Storm a red flag can stop the field in the bend.
	# Exercise the handoff from race control to the car in both cases.
	for red in [true, false]:
		sim.restart(3)
		car.rolling_start(1603, 209.)
		car.lap.start_grid()
		car.lap.next = track.gates.bsearch(1603)
		if red:
			sim.control.transition(Director.Phase.STOPPING, 0.)
		for i in 900:
			car.tyres.condition = .56
			if not red:
				# The following driver has run out of room in the queue.
				sim.player.race_limit = 0.
			sim.advance(Car.STEP, Vector3.UP, false)
			if not red and i == 19:
				check(car.brake == 1., "Limited emergency braking")
				break
			if red and (sim.control.suspended or car.stopped or car.impact_time):
				break
		if red:
			check(sim.control.suspended and car.speed == 0., "Red failed to stop the field")
			check(not car.stopped and not car.impact_time and car.lap.valid, "Wall on red")
	# Manual braking and the pit approach can still use full pressure.
	var probe := Car.new(track)
	for scenario in ["yellow", "manual", "red", "pit"]:
		probe.rolling_start(1660, 164.)
		probe.tyres.condition = .70
		probe.flag_cap = 0. if scenario == "red" else 22.
		if scenario == "pit":
			probe.speed_cap = 25.
		for i in 20:
			probe.advance(Car.STEP, Vector3(.45, 1., float(scenario == "manual")))
		check(not probe.throttle and not probe.stopped, "Expected power cut on " + scenario)
		if scenario in ["yellow", "red"]:
			check(probe.brake > .4 and probe.brake < .7, "No grip left for steering")
		else:
			check(probe.brake == 1., "Limited full braking on " + scenario)
	car.assist.braking = 2


func blocked_straight():
	# Reproduce a catch at the tunnel entrance on lap 60 in Storm. Keep
	# the slower car in lane. Only the test driver's B6 input changes.
	car.assist.braking = 1
	for response in ["none", "tap", "hold"]:
		sim.restart(3)
		car.rolling_start(1486, 190.6)
		car.lap.start_grid()
		car.lap.next = track.gates.bsearch(1486)
		car.throttle = 1.
		sim.player.read_player(car)
		var other := sim.rivals[0]
		other.row.progress = 1504.
		other.lane = -.83
		other.speed = 144.6 / 3.6
		sim.course.sample(other)
		var pair: Array[Race.Entry] = [sim.player, other]
		var input := Vector3.UP
		var braked := false
		for tick in 180:
			if response != "none" and tick % 12 == 0:
				input.z = float(tick < 72) if response == "hold" else brake_for_traffic()
				braked = braked or input.z > 0.
			car.advance(Car.STEP, input)
			sim.player.read_player(car)
			other.row.progress += other.speed * Car.STEP
			sim.course.sample(other)
			sim.contact.solve(pair, car, car.running_time)
			if sim.contact.count or car.stopped:
				break
		if response == "hold":
			check(braked and not car.stopped and not sim.contact.count, "No gap after braking")
			check(car.speed > 0. and other.station - car.station > 10., "Did not resume safely")
		elif response == "tap":
			check(braked and not car.stopped and not sim.contact.crash, "Missed slower car")
			check(sim.contact.closing_speed < 12., "Tap failed to reduce closing speed")
		else:
			check(sim.contact.crash and car.stopped and car.crashed, "No high-speed impact")
			check(not car.lap.valid and sim.contact.closing_speed > 18., "Lost impact speed")
		check(Contact.overlap(sim.player, other).z < .001, "Overlap after rear impact")
	car.assist.braking = 2


func pit_fork():
	# A lapped car on the right can be trapped between the wall and the
	# player peeling off to the pits. Exercise both contact pair orders.
	for mark in [7.5, 8., 8.75]:
		for reverse in [false, true]:
			sim.restart(3)
			sim.pit.book(1)
			var player := sim.player
			var other := sim.rivals[0]
			car.rolling_start(track.pit_in, 64.)
			car.lap.start_grid()
			car.lap.next = track.gates.size()
			player.row.progress = track.pit_in - .1
			player.read_player(car)
			sim.pit.approach()
			check(sim.pit.in_lane, "Did not take the pit fork")
			for i in 90:
				if sim.pit.index >= mark:
					break
				sim.pit.tick(Vector3.UP)
			other.row.progress = track.pit_in + .82
			other.lane = 3.6
			other.speed = 15.
			other.side_speed = 1.1
			sim.course.sample(other)
			var pair: Array[Race.Entry] = [player, other]
			if reverse:
				pair.reverse()
			var progress := player.row.progress
			var axis := player.axis
			check(Contact.overlap(player, other).z > .1, "Missing pit squeeze at %.1f" % mark)
			sim.contact.solve(pair, car, 10.)
			check(Contact.overlap(player, other).z < .001, "Car pinned at fork")
			check(player.row.progress == progress and player.axis == axis, "Gained time at fork")
			check(car.position == player.position and car.lateral == player.lane, "Split pose")
			check(
				not track.contact(other.position, other.axis, other.station, other.lane).z,
				"Rival through pit wall"
			)
			for i in 700:
				if sim.pit.index >= 75.:
					break
				sim.pit.tick(Vector3.UP)
			check(sim.pit.limited and not player.offset, "Approach correction persisted")
			var before := player.position
			sim.contact.give_room(player, Vector2.ONE, car)
			check(player.position == before, "Moved player out of the fast lane")
