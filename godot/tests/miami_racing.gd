extends "street_racing.gd"
## Miami 2024. Left-hand pole, a right-hand pit lane and garages on both sides of the stripe.


func _initialize():
	var survey := V.survey(V.MIAMI)
	var path := PackedVector3Array()
	for point in survey.path:
		path.append(Vector3(point[0], point[1], point[2]))
	track = Catalog.create(V.MIAMI, Road.new(path, survey.pit, survey))
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 2
	sim = Race.new(car)
	var args := OS.get_cmdline_user_args()
	if "--full" in args:
		var level := int(args[args.find("--full") + 1])
		var sky := int(args[args.find("--weather") + 1]) if "--weather" in args else MODE.DRY
		var laps := int(args[args.find("--laps") + 1]) if "--laps" in args else track.full_laps
		distance_test(laps, level, sky, 19)
	elif "--matrix" in args:
		matrix()
	else:
		layout()
		road_and_rain()
		pit_clearance()
		pit_priority(705)
		approach_line(150.)
		pit_contact()
		grid_recovery()
		start_rates()
		race(1, 2, 0)
		race(3, 0, 1)
	print("Miami Interactive • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))


func layout():
	var order := [1, 16, 55, 11, 4, 81, 63, 44, 27, 22, 18, 10, 31, 23, 14, 77, 2, 20, 24, 3]
	check_layout(order, 2, 57, 20, 11, 27, 322, -1.)
	# Magnussen served a penalty on lap 31, no third tyre change.
	var kev := sim.cars[17]
	check(kev.plan.size() == 2 and kev.plan[0].lap == 22 and kev.plan[1].lap == 28, "Penalty stop")
	var path := track.pit_path
	check(path.distance_at(sim.cars[0].box) < path.stripe, "Pole garage before stripe")
	check(path.distance_at(sim.player.box) > path.stripe, "Ferrari garage after stripe")


func road_and_rain():
	var lane := track.pit_path
	print("Pit lane m ", lane.length, " • stripe ", lane.stripe, " • span ", lane.span)
	check(lane.last == 729 and absf(lane.length - 728.703) < .1, "Pit odometer")
	check(absf(lane.stripe - 304.179) < .1 and lane.span == 779., "Pit reference")
	check(track.pit_kmh == 80 and track.limit_start == 136. and track.limit_end == 520., "Limit")
	check(track.pit_side == 1. and track.merge_lane > 0. and track.service_offset == 5.4, "Garage")
	lane_checks(1.)
	rain_edges()


func pit_clearance():
	# The divider tapers to 7.18 m at T19. The lane hugs its outside
	# face before passing the garages and taking the inside line at T1.
	var divider := PackedVector2Array()
	for station in range(5078, track.length + 392):
		divider.append(pit_wall(station % track.length))
	var entrance := PackedVector2Array([pit_wall(5034)])
	var exit := PackedVector2Array()
	for j in range(54, 181):
		entrance.append(outer_fence(j, 4.86))
	for j in range(600, 678):
		exit.append(outer_fence(j, 4.86))
	exit.append(pit_wall(468))
	check_route(divider, entrance, exit)
