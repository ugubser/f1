extends SceneTree
## Street race test driver shared across pit lanes with different limits.
const Catalog = preload("res://drive/catalog.gd")
const V = preload("res://venues.gd")
const Road = preload("res://replay/road.gd")
const Track = preload("res://drive/track.gd")
const Car = preload("res://drive/car.gd")
const Race = preload("res://drive/racing/race.gd")
const Contact = preload("res://drive/racing/contact.gd")
const Director = preload("res://drive/racing/director.gd")
const Weather = preload("res://drive/racing/weather.gd")
const StrategyHUD = preload("res://drive/racing/strategy_hud.gd")
const MODE = Weather.Mode
const DRILL = Director.Drill
var track: Track
var car: Car
var sim: Race
var checks := 0
var failures := 0
var watch_traffic := false


func check(ok: bool, label: String):
	checks += 1
	if not ok:
		failures += 1
		if failures <= 15:
			push_error(label)


func distance_test(laps: int, level: int, sky: int, stop_lap: int):
	check(laps in track.distances, "Invalid distance")
	check(level >= 0 and level < sim.course.LEVELS.size(), "Invalid pace")
	check(sky >= 0 and sky < Weather.NAMES.size(), "Invalid weather")
	if failures:
		return
	car.assist.braking = 1 if level == 1 else 2
	var dry := sky in [MODE.DRY, MODE.FOG]
	var stop := 4 if laps == 10 else stop_lap
	race(laps, level, stop if dry and laps >= 10 else 0, sky)
	for driver in sim.cars:
		check(not driver.row.ruling.disqualified, "Tyre disqualification " + driver.row.code)
		if laps == 1 or (dry and laps == 3):
			check(not driver.visits, "Unplanned short stop " + driver.row.code)
		elif dry:
			check(driver.visits > 0, "Missed tyre stop " + driver.row.code)


func lane_checks(garage_side := -1.):
	var lane := track.pit_path
	check(is_equal_approx(lane.progress(lane.stripe) + track.pit_in, float(track.length)), "Stripe")
	check(absf(lane.advance(lane.span - .01, .3) - lane.span - .29) < .002, "Lost merge tick")
	check(
		(
			is_equal_approx(sim.course.limit * 3.6, track.pit_kmh)
			and signf(track.service_offset) == garage_side
		),
		"Limiter or garage side"
	)
	# Start just shy of the speed line. A pre-step-only check used to
	# admit a one-tick overspeed when rivals entered in a close group.
	var course := sim.course
	var side := "left" if track.merge_lane < 0. else "right"
	check(StrategyHUD.exit_instruction(sim.pit).begins_with("Stay " + side), "Wrong merge advice")
	var free := sim.player.limit
	sim.player.limit = 0.
	check(StrategyHUD.exit_instruction(sim.pit) == "Giving way to traffic", "Ignored traffic")
	sim.player.limit = free
	var cut := course.limit_start
	var cap := course.limit
	check(course.regulated(cut - .05, cap + .1, cap + .04) == cap, "Late limiter")
	check(course.regulated(cut - .25, cap + .1, cap + .04) > cap, "Early limiter")
	check(course.regulated(cut, cap - 1., cap - 2.) == cap - 2., "Limiter added speed")
	check(course.regulated(course.limit_end, cap, cap + .07) > cap, "Limiter after release")
	for i in lane.points.size():
		var m := lane.distance_at(i)
		check(absf(lane.index_at(m) - i) < .0001, "Lost pit sample")
		check(absf(lane.distance_for(lane.progress(m)) - m) < .0001, "Distance conversion")
		if i:
			check(m > lane.distance_at(i - 1), "Non-monotonic pit distance")


func pit_contact():
	# The pit entry turns away from the main road before the final bends. A push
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


func grid_recovery():
	sim.restart(3)
	sim.pit.book(1)
	# Singapore's P9 is only six metres behind the stripe.
	for i in 60 if track.id == V.SINGAPORE else 120:
		sim.advance(Car.STEP, Vector3.UP, false)
	var opening := track.grid_progress(sim.course.indices[track.recorded_slot - 1]) < 0.
	if not opening:
		# The Ferrari starts beyond the stripe. The back half of the
		# grid occupies its recovery point until those cars have passed.
		check(not sim.recover() and car.lap.valid, "Reset into moving traffic")
		for i in 480:
			sim.advance(Car.STEP, Vector3.UP, false)
	var start := sim.player.row.progress
	check((start < 0.) == opening and car.lap.opening == opening, "Opening stripe")
	check(sim.recover(), "Grid recovery")
	check(sim.player.row.progress <= start and not sim.pit.requested, "Reset gained distance")
	check(
		car.lap.opening == opening and not car.lap.valid and car.lap.number == 1,
		"Reset earned a lap"
	)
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
				if driver.row.pit:
					continue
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
	# Guided steering and corner braking leave traffic to the driver.
	# Keep watching for a slower car through the braking zone even when
	# the passing straight has ended. A lap boundary can also split a pair.
	var zone := track.queue_zone
	var narrow := car.station >= zone.x and car.station <= zone.y
	if sim.player.protected or sim.player.row.pit:
		return 0.
	# A pit-lane starter can catch a queue at full speed. Look at least
	# one stopping distance ahead before assessing relative speed.
	var horizon := maxf(80., car.braking_distance(0.))
	for other in sim.rivals:
		var gap := sim.traffic.gap(sim.player, other)
		if gap <= 0. or gap > horizon or not other.on_track:
			continue
		if other.row.pit:
			var j := sim.course.pit_index(other)
			if j > track.shared_entry_end and j < track.merge_start:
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
		if (watch_traffic or laps == track.full_laps) and i % 12 == 0:
			input.z = brake_for_traffic()
		sim.advance(Car.STEP, input, false)
		if car.lap.number > old:
			check(gates == track.gates.size(), "Lap %d missed a timing gate" % old)
		if valid and not car.lap.valid:
			check(
				false,
				(
					"Lap %d invalid at station %.1f • contact %s %.1f m/s • offset %.1f"
					% [
						old,
						car.station,
						sim.contact.last_code,
						sim.contact.closing_speed,
						car.lateral
					]
				)
			)
		if pit.in_lane:
			if not was_in:
				pit_tick = sim.tick
				check(pit.locked and not sim.recover(), "Reset in the pit lane")
			if pit.limited:
				speed = maxf(speed, car.speed)
			if player.stopped and box_tick < pit_tick:
				box_tick = sim.tick
				check(
					not car.speed and absf(player.offset - track.service_offset) < .01,
					"Stopped off the apron"
				)
				check(absf(pit.index - player.box) < .001, "Wrong bay")
			if car.lap.number > old:
				check(
					absf(sim.course.pit_metres(player) - track.pit_path.stripe) < .35, "Pit timing"
				)
		if was_in and not pit.in_lane:
			merge_tick = sim.tick
			check(
				car.lap.next == track.gates.bsearch(track.pit_out) and not pit.locked,
				"Wrong gate at pit exit"
			)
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
		if laps == track.full_laps and player.row.laps >= next:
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
	check(
		sim.finished and sim.board.classified == track.roster.grid.size(),
		"Incomplete classification"
	)
	check(not player.row.ruling.disqualified, "Incorrect strategy")
	check(wall < .002 and overlap < .01, "Wall %.3f m or overlapping cars %.3f m" % [wall, overlap])
	check(
		speed * 3.6 <= track.pit_kmh + .001 and slip < .7,
		"Limiter %.3f km/h, step %.3f m" % [speed * 3.6, slip]
	)
	if box or calls:
		check(box_tick > pit_tick and merge_tick > box_tick and speed > 15., "Incomplete visit")
		check(player.visits > 0 and not sim.pit.in_lane and sim.pit.visit.fitted, "Missing tyres")
	# No stop is possible when the first pit entry is already on the final lap.
	if sky == MODE.SHOWERS and laps > 1:
		check(calls > 0 and player.row.ruling.used_rain_tyres, "No change in showers")
	if sky == MODE.STORM or drill == DRILL.SUSPEND:
		check(frozen and not sim.control.suspended, "No red flag and restart")
	if drill != DRILL.OFF:
		check(sim.control.rehearsed and sim.control.history.size() >= 3, "Skipped flag drill")
	if laps >= 10 and sky == MODE.DRY:
		for rival in sim.rivals:
			# A lapped car can cross the finish before its final optional
			# service (Silverstone, lap 50). Every earlier call must be met.
			var complete := rival.visits == rival.plan.size()
			if not complete and rival.visits < rival.plan.size():
				complete = rival.row.done and rival.row.laps <= rival.plan[rival.visits].lap
			check(
				complete and rival.visits > 0 and not rival.row.ruling.disqualified,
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


func rain_edges():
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


func check_route(
	divider: PackedVector2Array, entrance: PackedVector2Array, exit: PackedVector2Array
):
	var lane := track.pit_path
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


func pit_wall(i: int) -> Vector2:
	var axis := track.direction(i)
	return (
		track.points[i]
		+ Vector2(-axis.y, axis.x) * track.pit_side * track.surface.barrier(i, track.pit_side > 0.)
	)


func outer_fence(j: int, offset: float) -> Vector2:
	var points := track.pit_path.points
	var axis := points[j - 1].direction_to(points[j + 1])
	return points[j] + Vector2(-axis.y, axis.x) * track.pit_side * offset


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


func pit_priority(merge: int):
	sim.restart(3)
	var player := sim.player
	var rival := sim.rivals[0]
	var pair: Array[Race.Entry] = [player, rival]
	# Allow a stranded car to be passed even on the pit approach.
	# Keep the side committed to the pit fork clear.
	var fork := track.pit_side
	player.pit_start = track.pit_in
	player.row.progress = track.pit_in - 105.
	player.lane = 0.
	player.speed = 0.
	rival.row.progress = player.row.progress - 19.
	rival.lane = fork * .6
	sim.course.sample(player)
	sim.course.sample(rival)
	sim.traffic.overtake(rival, pair, player, 4., 0.)
	check(rival.target * fork < -2.6, "Blocked the pit fork")
	# A fast car catching the player on the pit side at the exit has priority.
	# The same car on the far side should not hold us in the pit lane.
	var path := track.pit_path
	player.row.pit = true
	player.speed = 29.
	player.row.progress = track.pit_in + path.progress(path.distance_at(merge))
	rival.row.progress = player.row.progress - 12.
	rival.speed = 45.
	sim.course.sample(player)
	for side in [-1., 1.]:
		rival.lane = side * 2.
		sim.course.sample(rival)
		sim.traffic.lane_plan(player, pair)
		check((player.limit < 50.) == (side == fork), "Incorrect pit exit priority")
	sim.restart(3)


func check_layout(
	order: Array,
	slot: int,
	laps_full: int,
	count_standing: int,
	before_line: int,
	stops: int,
	bay: int,
	pole := 1.
):
	var garages := {}
	var visits := 0
	check(sim.board.position == slot and sim.rivals.size() == 19, "Original player slot")
	check(track.distances == [1, 3, 10, laps_full], "Interactive distances")
	check(
		sim.course.boxes.size() == count_standing and sim.course.slots.size() == 20,
		"Painted a pit box"
	)
	for i in sim.cars.size():
		var entry := sim.cars[i]
		check(entry.number == order[i] and entry.row == sim.board.order[i], "Starting order %d" % i)
		check(not entry.spec.get("estimatedPace", false), "Missing clean pace")
		if i < count_standing:
			check((entry.row.progress < 0.) == (i >= before_line), "Opening stripe %d" % i)
			var box: Dictionary = entry.spec.box
			var fix := Track.flat(track.road.world(Vector2(box.x, box.y)))
			var delta := entry.tangent.cross(entry.position - fix)
			check(absf(delta - pole * (2.75 if i % 2 == 0 else -2.75)) < .001, "Grid lane %d" % i)
			check(
				not track.contact(entry.position, entry.axis, entry.station, entry.lane).z,
				"Grid wall"
			)
		for stop in entry.spec.strategy:
			var team: String = entry.spec.chassis
			check(garages.get(team, stop.bay) == stop.bay, "Different team apron")
			garages[team] = stop.bay
			visits += 1
	check(visits == stops and garages.size() == 10 and sim.player.box == bay, "Missing service")
	for laps in track.distances:
		sim.restart(laps)
		for entry in sim.cars:
			check(
				is_equal_approx(entry.stint.wear_rate, laps_full / 10. if laps == 10 else 1.),
				"Wear"
			)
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


func approach_line(distance := 195.):
	# A through car can arrive at nearly twice the speed of a car
	# entering the pits. Test the whole shared approach to the divider.
	sim.restart(track.full_laps)
	var rival := sim.rivals[0]
	var player := sim.player
	var pair: Array[Race.Entry] = [rival, player]
	rival.pit_start = track.pit_in
	var fork := track.pit_side
	rival.row.progress = track.pit_in - track.pit_approach_distance + 5.
	rival.speed = 74.
	rival.lane = 0.
	rival.commit_until = 0.
	sim.course.sample(rival)
	player.row.progress = rival.row.progress - 2.
	player.lane = 3.6 * fork
	player.speed = 80.
	sim.course.sample(player)
	sim.traffic.choose(rival, pair, 2.)
	check(rival.target * fork <= 1., "Pit entry cut off a car alongside")
	player.row.progress -= 200.
	sim.course.sample(player)
	var protected := 0
	for tick in 120 * 10:
		if tick % 6 == 0:
			sim.traffic.plan(pair, 2. + tick * Car.STEP)
		sim.course.move(rival, 2. + tick * Car.STEP, track.full_laps)
		if rival.station >= track.pit_in - distance:
			check(rival.lane * fork > 2.65, "Braking on racing line at %.1f" % rival.station)
			protected += 1
		if rival.row.pit and sim.course.pit_index(rival) > track.shared_entry_end:
			break
	check(protected > 360 and rival.row.pit, "Missed the fast approach")
	sim.restart(3)


func matrix():
	race(3, 0, 1, MODE.DRY, DRILL.VIRTUAL)
	race(3, 0, 1, MODE.DRY, DRILL.ESCORT)
	race(3, 0, 1, MODE.DRY, DRILL.SUSPEND)
	race(3, 1, 1, MODE.RAIN)
	race(3, 1, 1, MODE.STORM)
	race(1, 2, 0, MODE.FOG)
	race(10, 0, 0, MODE.SHOWERS)
	race(10, 0, 4)
