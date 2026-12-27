extends SceneTree
## Interactive Monaco races from lights to classification using the production
## solver. --full LEVEL [--weather MODE] runs all 78 laps. --matrix adds
## shorter races with weather and flag drills.
const V = preload("res://venues.gd")
const Road = preload("res://replay/road.gd")
const Monaco = preload("res://drive/monaco.gd")
const Car = preload("res://drive/car.gd")
const Race = preload("res://drive/racing/race.gd")
const Contact = preload("res://drive/racing/contact.gd")
const Director = preload("res://drive/racing/director.gd")
const Weather = preload("res://drive/racing/weather.gd")
const MODE = Weather.Mode
const DRILL = Director.Drill
var track: Monaco
var car: Car
var sim: Race
var checks := 0
var failures := 0


func check(ok: bool, label: String):
	checks += 1
	if not ok:
		failures += 1
		if failures <= 15:
			push_error(label)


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
	check(is_equal_approx(lane.progress(lane.stripe) + track.pit_in, float(track.length)), "Stripe")
	check(absf(lane.advance(lane.span - .01, .3) - lane.span - .29) < .002, "Lost merge tick")
	check(
		is_equal_approx(sim.course.limit * 3.6, 60.) and track.service_offset < 0.,
		"Limiter or garage side"
	)
	# Start just shy of the speed line. A pre-step-only check used to
	# admit a one-tick overspeed when rivals entered in a close group.
	var course := sim.course
	var cut := course.limit_start
	var cap := course.limit
	check(course.regulated(cut - .05, cap + .1, cap + .04) == cap, "Late limiter")
	check(course.regulated(cut - .2, cap + .1, cap + .04) > cap, "Early limiter")
	check(course.regulated(cut, cap - 1., cap - 2.) == cap - 2., "Limiter added speed")
	check(course.regulated(course.limit_end, cap, cap + .07) > cap, "Limiter after release")
	for i in lane.points.size():
		var m := lane.distance_at(i)
		check(absf(lane.index_at(m) - i) < .0001, "Lost pit sample")
		check(absf(lane.distance_for(lane.progress(m)) - m) < .0001, "Distance conversion")
		if i:
			check(m > lane.distance_at(i - 1), "Non-monotonic pit distance")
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


func pit_contact():
	# The pit entry turns away from the main road at Rascasse. A push
	# across the lane must not move the car along the race clock's axis.
	sim.restart(10)
	var driver := sim.rivals[0]
	driver.row.pit = true
	driver.pit_start = track.pit_in
	driver.entry_lane = 0.
	var path := track.pit_path
	for j in [36, 119, 313, 463, 606]:
		var s := path.distance_at(j)
		driver.row.progress = track.pit_in + path.progress(s)
		driver.side_push = 0.
		sim.course.sample(driver)
		var before := driver.position
		var axis := path.points[j - 3].direction_to(path.points[j + 3])
		var across := Vector2(-axis.y, axis.x) * .45
		sim.contact.displace(driver, across)
		check(driver.position.distance_to(before + across) < .001, "Side push at pit %d" % j)
		sim.contact.displace(driver, axis * .37)
		var travel := sim.course.pit_metres(driver) - s
		check(absf(travel - .37) < .0001, "Lengthwise push at pit %d" % j)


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


func grid_recovery():
	sim.restart(3)
	sim.pit.book(1)
	for i in 120:
		sim.advance(Car.STEP, Vector3.UP, false)
	var start := sim.player.row.progress
	check(start < 0. and car.lap.opening and sim.recover(), "Failed pre-stripe reset")
	check(sim.player.row.progress <= start and not sim.pit.requested, "Reset gained distance")
	check(car.lap.opening and not car.lap.valid and car.lap.number == 1, "Reset earned a lap")
	for other in sim.rivals:
		check(car.position.distance_to(other.position) >= 10., "Recovered onto a rival")


func start_rates():
	var expected := []
	for hz in [24, 30, 60, 120, 144]:
		sim.restart(3)
		var worst := 0.
		for i in 8 * hz:
			sim.advance(1. / hz, Vector3.UP, false)
			for driver in sim.rivals:
				var wall := track.contact(driver.position, driver.axis, driver.station, driver.lane)
				worst = maxf(worst, wall.z)
		check(not car.lap.opening and car.lap.number == 1 and car.lap.valid, "Opening lap")
		check(worst < .001, "Clipped starting divider at %d Hz" % hz)
		var state := [sim.tick, sim.board.position]
		for driver in sim.cars:
			state.append(driver.position)
		if expected.is_empty():
			expected = state
		check(state == expected, "Launch changed at %d Hz" % hz)


func brake_for_traffic() -> float:
	# The corner aids do not drive in traffic. The test driver queues at
	# Fairmont and brakes for slower cars on the passing straights when
	# the closing speed could trigger a virtual safety car.
	var zone := track.queue_zone
	var narrow := car.station >= zone.x and car.station <= zone.y
	if sim.player.protected or sim.player.row.pit:
		return 0.
	if not narrow and not track.can_pass(int(car.station)):
		return 0.
	for other in sim.rivals:
		var gap := other.station - car.station
		if gap <= 0. or gap > 80. or not other.on_track or other.row.pit:
			continue
		var closing := car.speed - other.speed
		if not narrow and (closing < 12. or absf(other.lane - car.lateral) > 2.3):
			continue
		if closing > .5 and gap < 10. + .2 * car.speed + closing * closing / 20.:
			return 1.
	return 0.


func race(laps: int, level: int, box: int, sky := MODE.DRY, drill := DRILL.OFF):
	sim.course.set_level(car, level)
	sim.restart(laps)
	sim.select_weather(sky)
	sim.control.drill = drill
	sim.pit.book(box)
	var speed := 0.
	var wall := 0.
	var overlap := 0.
	var slip := 0.
	var pit_tick := -1
	var box_tick := -1
	var merge_tick := -1
	var calls := 0
	var input := Vector3.UP
	var frozen := false
	var next := 0
	var player := sim.player
	for i in (160 * laps + 120) * 120:
		if car.stopped or player.row.done:
			break
		if sim.control.suspended:
			frozen = true
		if sim.weather.wet and not box and i % 60 == 0 and not sim.pit.requested:
			calls += int(sim.accept_advice())
		var before := car.position
		var old := car.lap.number
		var gates := car.lap.next
		var valid := car.lap.valid
		var pit := sim.pit
		var was_in := pit.in_lane
		if laps == track.full_laps and i % 12 == 0:
			input.z = brake_for_traffic()
		sim.advance(Car.STEP, input, false)
		if car.lap.number > old:
			check(gates == track.gates.size(), "Lap %d missed a timing gate" % old)
		if valid and not car.lap.valid:
			check(false, "Lap %d invalid at station %.1f" % [old, car.station])
		if pit.in_lane:
			if not was_in:
				pit_tick = sim.tick
				check(pit.locked and not sim.recover(), "Reset in the pit lane")
			if pit.limited:
				speed = maxf(speed, car.speed)
			if player.stopped and box_tick < pit_tick:
				box_tick = sim.tick
				check(not car.speed and absf(player.offset + 3.65) < .01, "Stopped off the apron")
				check(absf(pit.index - 189.) < .001, "Wrong bay")
			if car.lap.number > old:
				check(
					absf(sim.course.pit_metres(player) - track.pit_path.stripe) < .35, "Pit timing"
				)
		if was_in and not pit.in_lane:
			merge_tick = sim.tick
			check(car.lap.next == 1 and not pit.locked, "Did not clear Sainte Dévote gate")
		if was_in or pit.in_lane:
			slip = maxf(slip, car.position.distance_to(before))
		for entry in sim.rivals:
			if i % 4 == 0 and entry.on_track and not entry.row.pit:
				var hit := track.contact(entry.position, entry.axis, entry.station, entry.lane)
				wall = maxf(wall, hit.z)
			elif entry.row.pit:
				var j := sim.course.pit_index(entry)
				if j >= track.limit_start and j < track.limit_end:
					speed = maxf(speed, entry.speed)
		var pairs := sim.traffic.pairs
		for k in range(0, pairs.size(), 2):
			if pairs[k].on_track and pairs[k + 1].on_track:
				overlap = maxf(overlap, Contact.overlap(pairs[k], pairs[k + 1]).z)
		if laps == 78 and player.row.laps >= next:
			next += 10
			print(
				"Lap ",
				player.row.laps + 1,
				" • P",
				sim.board.position,
				" • ",
				player.visits,
				" visits"
			)
	check(player.row.done and not car.stopped, "Driver never reached the flag")
	check(not sim.board.invalid_laps and not sim.board.recoveries, "Unclean assisted race")
	if player.row.done:
		sim.complete(240 * 120)
	check(sim.finished and sim.board.classified == 20, "Incomplete classification")
	check(not player.row.ruling.disqualified, "Incorrect strategy")
	check(wall < .002 and overlap < .01, "Wall %.3f m or overlapping cars %.3f m" % [wall, overlap])
	check(
		speed * 3.6 <= 60.001 and slip < .7, "Limiter %.3f km/h, step %.3f m" % [speed * 3.6, slip]
	)
	if box or calls:
		check(box_tick > pit_tick and merge_tick > box_tick and speed > 15., "Incomplete visit")
		check(player.visits > 0 and not sim.pit.in_lane and sim.pit.visit.fitted, "Missing tyres")
	if sky == MODE.SHOWERS:
		check(calls > 0 and player.row.ruling.used_rain_tyres, "No change in showers")
	if sky == MODE.STORM or drill == DRILL.SUSPEND:
		check(frozen and not sim.control.suspended, "No red flag and restart")
	if drill != DRILL.OFF:
		check(sim.control.rehearsed and sim.control.history.size() >= 3, "Skipped flag drill")
	if laps >= 10 and sky == MODE.DRY:
		for rival in sim.rivals:
			check(
				rival.visits == 1 and not rival.row.ruling.disqualified,
				"Strategy " + rival.row.code
			)
	print(
		(
			(
				"%d lap(s) • pace %d • weather %d • drill %d • P%d "
				+ "• stops %d • attempts %d • contacts %d • peak %.3f km/h • flags "
			)
			% [
				laps,
				level,
				sky,
				drill,
				sim.board.position,
				player.visits,
				sim.traffic.passes,
				sim.contact.count,
				speed * 3.6
			]
		),
		sim.control.history
	)
