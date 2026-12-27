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
		pit_clearance()
		pit_priority()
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
	sim.restart(3)
	sim.select_weather(MODE.RAIN)
	var water := sim.weather.surface
	var edges := track.surface.edges
	for i in track.length:
		check(is_zero_approx(water.column(i, -edges[i].x)), "Left UV")
		check(is_equal_approx(water.column(i, edges[i].y), 14.), "Right UV")
		check(is_equal_approx(water.column(i, (edges[i].y - edges[i].x) * .5), 7.), "Middle UV")
		check(water.sample(i, 0.) > 0., "False rain shelter")
	sim.select_weather(MODE.DRY)


func pit_clearance():
	# Reconstruct the divider and both outside fences from the Blender
	# marina_pits.exits and singapore_survey profiles. Compare the actual
	# simulated chassis to the fences, including its yaw as it blends in.
	var lane := track.pit_path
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
	sim.restart(3)
	var car_in_lane := sim.player
	car_in_lane.row.pit = true
	car_in_lane.pit_start = track.pit_in
	var profile := track.lanes[track.pit_in]
	for offset: float in [-profile.x, 0., profile.y]:
		car_in_lane.entry_lane = offset
		for j in lane.points.size():
			car_in_lane.row.progress = track.pit_in + lane.progress(lane.distance_at(j))
			sim.course.sample(car_in_lane)
			var clear := clears_fence(divider) and clears_fence(entrance if j < 200 else exit)
			check(clear, "Hit the pit wall at %d from %.2f m" % [j, offset])
	sim.restart(3)


func left_wall(i: int) -> Vector2:
	var axis := track.direction(i)
	return track.points[i] + Vector2(axis.y, -axis.x) * track.surface.barrier(i, false)


func outer_fence(j: int, offset: float) -> Vector2:
	var points := track.pit_path.points
	var axis := points[j - 1].direction_to(points[j + 1])
	return points[j] + Vector2(axis.y, -axis.x) * offset


func clears_fence(wall: PackedVector2Array) -> bool:
	var centre := sim.player.position
	var along := sim.player.axis * Contact.HALF_LENGTH
	for i in range(1, wall.size()):
		if wall[i].distance_squared_to(centre) > 36.:
			continue
		var nearest := Geometry2D.get_closest_points_between_segments(
			centre - along, centre + along, wall[i - 1], wall[i]
		)
		if nearest[0].distance_to(nearest[1]) <= Contact.HALF_WIDTH:
			return false
	return true


func pit_priority():
	sim.restart(3)
	var player := sim.player
	var rival := sim.rivals[0]
	var pair: Array[Race.Entry] = [player, rival]
	# Allow a stranded car to be passed even in the approach to Turn 18.
	# A left-side pass would block its committed turn into the pits.
	player.pit_start = track.pit_in
	player.row.progress = track.pit_in - 105.
	player.lane = 0.
	player.speed = 0.
	rival.row.progress = player.row.progress - 19.
	rival.lane = -.6
	sim.course.sample(player)
	sim.course.sample(rival)
	sim.traffic.overtake(rival, pair, player, 4., 0.)
	check(rival.target > 2.6, "Blocked the left-hand pit fork")
	# A fast car catching the player on the left at the exit has priority.
	# The same car on the far side should not hold us in the pit lane.
	var path := track.pit_path
	player.row.pit = true
	player.speed = 29.
	player.row.progress = track.pit_in + path.progress(path.distance_at(729))
	rival.row.progress = player.row.progress - 12.
	rival.speed = 45.
	sim.course.sample(player)
	for side in [-1., 1.]:
		rival.lane = side * 2.
		sim.course.sample(rival)
		sim.traffic.lane_plan(player, pair)
		check((player.limit < 50.) == (side < 0.), "Incorrect pit exit priority")
	sim.restart(3)
