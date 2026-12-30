extends "street_racing.gd"
## Azerbaijan 2024. Pole is past the stripe, with two simultaneous pit starts.
const Baku = preload("res://drive/baku.gd")


func _initialize():
	var survey := V.survey(V.BAKU)
	var path := PackedVector3Array()
	for point in survey.path:
		path.append(Vector3(point[0], point[1], point[2]))
	track = Baku.new(Road.new(path, survey.pit, survey))
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 2
	sim = Race.new(car)
	var args := OS.get_cmdline_user_args()
	if "--full" in args:
		var level := int(args[args.find("--full") + 1])
		var sky := int(args[args.find("--weather") + 1]) if "--weather" in args else MODE.DRY
		var laps := int(args[args.find("--laps") + 1]) if "--laps" in args else track.full_laps
		distance_test(laps, level, sky)
	elif "--matrix" in args:
		matrix()
	else:
		layout()
		pit_start()
		late_calls()
		road_and_rain()
		pit_clearance()
		pit_priority(797)
		approach_line()
		pit_contact()
		grid_recovery()
		start_rates()
		race(1, 2, 0)
		race(3, 0, 1)
	print("Baku Interactive • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))


func distance_test(laps: int, level: int, sky: int):
	check(laps in track.distances, "Invalid distance")
	check(level >= 0 and level < sim.course.LEVELS.size(), "Invalid pace")
	check(sky >= 0 and sky < Weather.NAMES.size(), "Invalid weather")
	if failures:
		return
	car.assist.braking = 1 if level == 1 else 2
	var dry := sky in [MODE.DRY, MODE.FOG]
	var stop := 4 if laps == 10 else 16
	race(laps, level, stop if dry and laps >= 10 else 0, sky)
	for driver in sim.cars:
		check(not driver.row.ruling.disqualified, "Tyre disqualification " + driver.row.code)
		if laps == 1 or (dry and laps == 3):
			check(not driver.visits, "Unplanned short stop " + driver.row.code)
		elif dry:
			check(driver.visits > 0, "Missed tyre stop " + driver.row.code)


func layout():
	var order := [16, 81, 55, 11, 63, 1, 14, 43, 23, 50, 22, 27, 18, 3, 4, 77, 24, 10, 44, 31]
	check_layout(order, 1, 51, 18, 9, 22, 320)
	check(sim.cars[7].spec.code == "COL" and sim.cars[9].spec.code == "BEA", "2024 substitutes")


func late_calls():
	sim.restart(51)
	var oco := sim.cars[19]
	# Let the two pit starters merge before testing dry strategy calls.
	for i in 28 * 120:
		sim.advance(Car.STEP, Vector3.UP, false)
	var gas := sim.cars[17]
	var old := gas.pit_start
	var fork := 45 * track.length + track.pit_in
	gas.row.laps = 45
	gas.row.progress = fork - track.pit_approach_distance - 20.
	oco.row.laps = 45
	oco.row.progress = fork - 50.
	var ham := sim.cars[18]
	ham.fit("HARD")
	var planned := ham.pit_start
	sim.course.protect_stops(sim.rivals)
	check(gas.pit_start == fork and gas.pit_start < old, "Missed early call")
	check(oco.pit_start == fork + track.length, "Too late to turn in")
	check(ham.pit_start == planned, "Changed a completed strategy")
	check(gas.spec.strategy[0].lap == 50 and oco.spec.strategy[0].lap == 49, "Changed source")
	sim.restart(51)
	check(sim.cars[17].pit_start == old, "Strategy carried into restart")


func pit_start():
	for sky in [MODE.DRY, MODE.RAIN, MODE.SHOWERS]:
		sim.restart(51)
		sim.select_weather(sky)
		sim.select_rules(sim.rules)
		var ham := sim.cars[18]
		var oco := sim.cars[19]
		var lane := track.pit_path
		check(sim.control.leader(sim.cars) == sim.player, "Starter led the field")
		check(sim.board.order[18] == ham.row and sim.board.order[19] == oco.row, "Queue order")
		var waiting := [lane.points[582], lane.points[575]]
		var merged := [false, false]
		for i in 30 * 120:
			sim.advance(Car.STEP, Vector3.UP, false)
			for k in 2:
				if merged[k]:
					continue
				var driver := sim.cars[18 + k]
				if sim.time < 10.9:
					check(
						driver.row.queued and not driver.speed and driver.position == waiting[k],
						"Early release"
					)
				elif sim.time > 10.91:
					check(not driver.row.queued, "Missed green")
				check(driver.position.distance_to(waiting[k]) < .5, "Discontinuous pit start")
				waiting[k] = driver.position
				if not driver.row.pit:
					check(
						absf(driver.station - 497.) < .5 and not driver.row.laps,
						"Wrong first merge"
					)
					check(not driver.stop_index and not driver.visits, "Counted launch as a stop")
					if sky == MODE.DRY:
						var pit_lap := 12 if k == 0 else 49
						check(
							driver.pit_start == (pit_lap - 1) * track.length + track.pit_in,
							"Lost first stop"
						)
					else:
						check(is_inf(driver.pit_start), "Unscheduled wet visit")
					merged[k] = true
			check(ham.row.progress > oco.row.progress, "Reversed the queue")
			check(Contact.overlap(ham, oco).z < .01, "Starting cars intersect")
			if merged[1]:
				break
		check(merged[0] and merged[1], "Stranded in the lane")
	sim.restart(3)
	sim.select_weather(MODE.DRY)


func road_and_rain():
	var lane := track.pit_path
	check(lane.last == 823 and absf(lane.length - 823.407) < .1, "Pit odometer")
	check(absf(lane.stripe - 339.882) < .1 and lane.span == 834., "Pit reference")
	check(track.pit_kmh == 80 and track.limit_start == 200. and track.limit_end == 548., "Limit")
	check(track.pit_side == -1. and track.merge_lane < 0. and track.service_offset == -5., "Garage")
	lane_checks()
	rain_edges()


func pit_clearance():
	# Match azadliq.merging_barriers and both straight runs outside the garages.
	var divider := PackedVector2Array()
	for station in range(5702, track.length + 403):
		divider.append(left_wall(station % track.length))
	var entrance := PackedVector2Array([left_wall(5650)])
	var exit := PackedVector2Array()
	for j in range(27, 200):
		entrance.append(outer_fence(j, maxf(3.47, 6.42 - (j - 26) * .128) if j < 82 else 3.44))
	for j in range(549, 789):
		exit.append(outer_fence(j, 3.44))
	exit.append(left_wall(465))
	check_route(divider, entrance, exit)
