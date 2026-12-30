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
	var order := [63, 55, 10, 16, 1, 4, 22, 81, 27, 44, 31, 20, 24, 30, 11, 14, 23, 18, 77, 43]
	check_layout(order, 4, 50, 19, 8, 38, 317)
	check(sim.cars[10].plan[0].lap == 12, "Counted Ocon's lap 11 transit as a stop")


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
