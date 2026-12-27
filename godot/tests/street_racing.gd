extends SceneTree
## Street race test driver shared between the two 60 km/h lanes.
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


func check(ok: bool, label: String):
	checks += 1
	if not ok:
		failures += 1
		if failures <= 15:
			push_error(label)


func lane_checks():
	var lane := track.pit_path
	check(is_equal_approx(lane.progress(lane.stripe) + track.pit_in, float(track.length)), "Stripe")
	check(absf(lane.advance(lane.span - .01, .3) - lane.span - .29) < .002, "Lost merge tick")
	check(
		is_equal_approx(sim.course.limit * 3.6, 60.) and track.service_offset < 0.,
		"Limiter or garage side"
	)
	# Start just shy of the speed line. A pre-step-only check used to
	# admit a one-tick overspeed when rivals entered in a close group.
	var course := sim.course
	var side := "left" if track.id == V.SINGAPORE else "right"
	check(StrategyHUD.exit_instruction(sim.pit).begins_with("Stay " + side), "Wrong merge advice")
	var free := sim.player.limit
	sim.player.limit = 0.
	check(StrategyHUD.exit_instruction(sim.pit) == "Giving way to traffic", "Ignored traffic")
	sim.player.limit = free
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
	# the hairpin and brakes for slower cars on the passing straights when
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
				(
					rival.visits == rival.plan.size()
					and rival.visits > 0
					and not rival.row.ruling.disqualified
				),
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
