extends "street_racing.gd"
## Marina Bay 2024. Both the timed start and the service route straddle
## station zero. Test the complete field at game speed without the renderer.
const Singapore = preload("res://drive/singapore.gd")


func _initialize():
	var survey := V.survey(V.SINGAPORE)
	var path := PackedVector3Array()
	for point in survey.path:
		path.append(Vector3(point[0], point[1], point[2]))
	track = Singapore.new(Road.new(path, survey.pit, survey))
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 2
	sim = Race.new(car)
	var args := OS.get_cmdline_user_args()
	if "--full" in args:
		var level := int(args[args.find("--full") + 1])
		var sky := int(args[args.find("--weather") + 1]) if "--weather" in args else MODE.DRY
		car.assist.braking = 1 if level == 1 else 2
		race(62, level, 36 if sky in [MODE.DRY, MODE.FOG] else 0, sky)
	elif "--matrix" in args:
		matrix()
	else:
		layout()
		road_and_rain()
		pit_clearance()
		pit_priority(729)
		pit_contact()
		grid_recovery()
		start_rates()
		race(1, 2, 0)
		race(3, 0, 1)
	print("Singapore Interactive • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))


func layout():
	var garages := {}
	var visits := 0
	var order := [4, 1, 44, 63, 81, 27, 14, 22, 16, 55, 23, 43, 11, 20, 31, 3, 18, 10, 77, 24]
	check(sim.board.position == 9 and sim.rivals.size() == 19, "Original player grid spot")
	check(track.distances == [1, 3, 10, 62], "Interactive formats")
	for i in sim.cars.size():
		var entry := sim.cars[i]
		check(entry.number == order[i] and entry.row == sim.board.order[i], "Grid order at %d" % i)
		check((entry.row.progress < 0.) == (i >= 8), "Opening stripe %d" % i)
		# The survey line can sit off the recorded grid fix. Check the
		# actual displacement of each fix, including rows across the stripe.
		var box: Dictionary = entry.spec.box
		var fix := Track.flat(track.road.world(Vector2(box.x, box.y)))
		var delta := entry.tangent.cross(entry.position - fix)
		check(absf(delta - (2.75 if i % 2 == 0 else -2.75)) < .001, "Lane at %d" % i)
		check(
			not track.contact(entry.position, entry.axis, entry.station, entry.lane).z, "Grid wall"
		)
		check(not entry.spec.get("estimatedPace", false), "Missing clean pace")
		for stop in entry.spec.strategy:
			var team: String = entry.spec.chassis
			check(garages.get(team, stop.bay) == stop.bay, "Different team apron")
			garages[team] = stop.bay
			visits += 1
	check(visits == 23 and garages.size() == 10 and sim.player.box == 326, "Missing service")
	for laps in track.distances:
		sim.restart(laps)
		for entry in sim.cars:
			check(is_equal_approx(entry.stint.wear_rate, 6.2 if laps == 10 else 1.), "Wrong wear")
			check(entry.row.ruling.compulsory == (laps >= 10), "Wrong tyre rule")
			if entry.human:
				continue
			if laps < 10:
				check(is_inf(entry.pit_start), "Forced stop in short race")
				continue
			var stop := entry.plan[0] as Dictionary
			check(stop.compound != entry.compound and stop.lap < laps, "Illegal rival stop")
			check(entry.pit_start == (stop.lap - 1) * track.length + track.pit_in, "Wrong stop lap")
			if laps == 10:
				check(stop.lap >= 3 and stop.lap <= 7, "Uncompressed rival plan")


func road_and_rain():
	var lane := track.pit_path
	check(lane.last == 762 and absf(lane.length - 762.65) < .1, "Pit odometer")
	check(absf(lane.stripe - 327.51) < .1 and lane.span == 788., "Pit reference line")
	check(
		(
			track.pit_side == -1.
			and track.merge_lane < 0.
			and is_equal_approx(track.service_offset, -5.67)
		),
		"Pit side"
	)
	lane_checks()
	rain_edges()


func pit_clearance():
	# Reconstruct the divider and both outside fences from the Blender
	# marina_pits.exits and singapore_survey profiles. Compare the actual
	# simulated chassis to the fences, including its yaw as it blends in.
	var divider := PackedVector2Array()
	for station in range(4585, track.length + 392):
		divider.append(left_wall(station % track.length))
	var entrance := PackedVector2Array([left_wall(4530)])
	var exit := PackedVector2Array()
	for j in range(9, 170):
		entrance.append(outer_fence(j, maxf(3.54, 9.26 - (j - 9) * .147)))
	for j in range(552, 762):
		exit.append(outer_fence(j, minf(15.34, 3.54 + maxi(0, j - 719) * .39)))
	exit.append(left_wall(446))
	check_route(divider, entrance, exit)
