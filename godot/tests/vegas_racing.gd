extends "street_racing.gd"
## Las Vegas 2024. Verify both sides of the stripe and the separate pit start.
const Vegas = preload("res://drive/vegas.gd")


func _initialize():
	var survey := V.survey(V.VEGAS)
	var path := PackedVector3Array()
	for point in survey.path:
		path.append(Vector3(point[0], point[1], point[2]))
	track = Vegas.new(Road.new(path, survey.pit, survey))
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 2
	sim = Race.new(car)
	var args := OS.get_cmdline_user_args()
	if "--full" in args:
		var level := int(args[args.find("--full") + 1])
		var sky := int(args[args.find("--weather") + 1]) if "--weather" in args else MODE.DRY
		car.assist.braking = 1 if level == 1 else 2
		race(50, level, 17 if sky in [MODE.DRY, MODE.FOG] else 0, sky)
	elif "--matrix" in args:
		matrix()
	else:
		layout()
		pit_start()
		road_and_rain()
		pit_clearance()
		pit_priority(632)
		approach_line()
		pit_contact()
		grid_recovery()
		start_rates()
		race(1, 2, 0)
		race(3, 0, 1)
	print("Las Vegas Interactive • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))


func layout():
	var garages := {}
	var visits := 0
	var order := [63, 55, 10, 16, 1, 4, 22, 81, 27, 44, 31, 20, 24, 30, 11, 14, 23, 18, 77, 43]
	check(sim.board.position == 4 and sim.rivals.size() == 19, "Original player slot")
	check(track.distances == [1, 3, 10, 50], "Interactive distances")
	check(sim.course.boxes.size() == 19 and sim.course.slots.size() == 20, "Painted a pit box")
	for i in sim.cars.size():
		var entry := sim.cars[i]
		check(entry.number == order[i] and entry.row == sim.board.order[i], "Starting order %d" % i)
		check(not entry.spec.get("estimatedPace", false), "Missing clean pace")
		if entry.number != 43:
			check((entry.row.progress < 0.) == (i >= 8), "Opening stripe %d" % i)
			var box: Dictionary = entry.spec.box
			var fix := Track.flat(track.road.world(Vector2(box.x, box.y)))
			var delta := entry.tangent.cross(entry.position - fix)
			check(absf(delta - (2.75 if i % 2 == 0 else -2.75)) < .001, "Grid lane %d" % i)
			check(
				not track.contact(entry.position, entry.axis, entry.station, entry.lane).z,
				"Grid wall"
			)
		for stop in entry.spec.strategy:
			var team: String = entry.spec.chassis
			check(garages.get(team, stop.bay) == stop.bay, "Different team apron")
			garages[team] = stop.bay
			visits += 1
	check(visits == 38 and garages.size() == 10 and sim.player.box == 317, "Missing service")
	check(sim.cars[10].plan[0].lap == 12, "Counted Ocon's lap 11 transit as a stop")
	for laps in track.distances:
		sim.restart(laps)
		for entry in sim.cars:
			check(is_equal_approx(entry.stint.wear_rate, 5. if laps == 10 else 1.), "Wear")
			check(entry.row.ruling.compulsory == (laps >= 10), "Wrong tyre rule")
			if entry.human or entry.row.queued:
				continue
			if laps < 10:
				check(is_inf(entry.pit_start), "Short race stop")
				continue
			var stop: Dictionary = entry.plan[0]
			check(stop.compound != entry.compound and stop.lap < laps, "Illegal first stop")
			check(entry.pit_start == (stop.lap - 1) * track.length + track.pit_in, "Stop lap")
			if laps == 10:
				check(stop.lap >= 3 and stop.lap <= 7, "Sprint window")


func approach_line():
	# A through car can arrive at nearly twice the speed of a car
	# entering the pits here. The two roads share a straight for 63 m.
	sim.restart(50)
	var rival := sim.rivals[0]
	var player := sim.player
	var pair: Array[Race.Entry] = [rival, player]
	rival.pit_start = track.pit_in
	rival.row.progress = track.pit_in - 360.
	rival.speed = 74.
	rival.lane = 0.
	rival.commit_until = 0.
	sim.course.sample(rival)
	player.row.progress = rival.row.progress - 2.
	player.lane = -3.6
	player.speed = 80.
	sim.course.sample(player)
	sim.traffic.choose(rival, pair, 2.)
	check(rival.target >= -1., "Pit entry cut off a car alongside")
	player.row.progress -= 200.
	sim.course.sample(player)
	var protected := 0
	for tick in 120 * 10:
		if tick % 6 == 0:
			sim.traffic.plan(pair, 2. + tick * Car.STEP)
		sim.course.move(rival, 2. + tick * Car.STEP, 50)
		if rival.station >= track.pit_in - 195.:
			check(rival.lane < -2.65, "Braking on racing line at %.1f" % rival.station)
			protected += 1
		if rival.row.pit and sim.course.pit_index(rival) > track.shared_entry_end:
			break
	check(protected > 360 and rival.row.pit, "Missed the fast approach")
	sim.restart(3)


func pit_start():
	for sky in [MODE.DRY, MODE.RAIN, MODE.SHOWERS]:
		sim.restart(50)
		sim.select_weather(sky)
		sim.select_rules(sim.rules)
		var col := sim.rivals.back() as Race.Entry
		var start := track.pit_path.points[505]
		check(col.number == 43 and col.row.queued and col.row.pit, "Pit starter")
		check(sim.control.leader(sim.cars).number == 63, "Starter led the field")
		check(sim.board.order.back() == col.row and sim.board.position == 4, "Queue order")
		var prev := start
		for i in 30 * 120:
			sim.advance(Car.STEP, Vector3.UP, false)
			if sim.time < 12.491:
				check(col.row.queued and col.position == start and not col.speed, "Early release")
			elif sim.time > 12.5:
				check(not col.row.queued, "Missed green")
			check(prev.distance_to(col.position) < .5, "Discontinuous pit exit")
			prev = col.position
			if not col.row.pit:
				break
		check(not col.row.pit and absf(col.station - 416.) < .5, "First merge")
		check(not col.stop_index and not col.visits and not col.row.laps, "Phantom service")
		if sky == MODE.DRY:
			check(col.pit_start == 15 * track.length + track.pit_in, "Lost first stop")
			check(col.plan[0].compound == "MEDIUM" and col.compound == "HARD", "Wrong tyres")
		else:
			check(is_inf(col.pit_start), "Unscheduled wet visit")
	sim.restart(3)
	sim.select_weather(MODE.DRY)


func road_and_rain():
	var lane := track.pit_path
	check(lane.last == 660 and absf(lane.length - 659.736) < .1, "Pit odometer")
	check(absf(lane.stripe - 268.247) < .1 and lane.span == 692., "Pit reference")
	check(track.pit_kmh == 80 and track.limit_start == 188. and track.limit_end == 503., "Limit")
	check(
		(
			track.pit_side == -1.
			and track.merge_lane < 0.
			and is_equal_approx(track.service_offset, -5.45)
		),
		"Garage"
	)
	lane_checks()
	rain_edges()


func pit_clearance():
	# Reconstruct vegas_pits.exits and the survey's divider. Sweep the
	# whole chassis at yaw, from both extremes of the entry as well as centre.
	var divider := PackedVector2Array()
	for station in range(5942, track.length + 307):
		divider.append(left_wall(station % track.length))
	var entrance := PackedVector2Array([left_wall(5884)])
	var exit := PackedVector2Array()
	for j in range(6, 178):
		entrance.append(outer_fence(j, maxf(3.57, 10.36 - (j - 6) * .14)))
	for j in range(515, 660):
		exit.append(outer_fence(j, 3.57 + maxi(0, j - 635) * .145))
	exit.append(left_wall(416))
	check_route(divider, entrance, exit)
