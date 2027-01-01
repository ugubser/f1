extends RefCounted
## One deterministic local simulation. It has no replay client, transport,
## historical classification or dependency on a wall clock. The player still
## goes through the normal Drive car, throttle interlock and all timing gates.
const Car = preload("res://drive/car.gd")
const Standings = preload("res://drive/standings.gd")
const Course = preload("res://drive/racing/course.gd")
const Entry = preload("res://drive/racing/entry.gd")
const Traffic = preload("res://drive/racing/traffic.gd")
const Contact = preload("res://drive/racing/contact.gd")
const Stint = preload("res://drive/racing/stint.gd")
const PlayerPit = preload("res://drive/racing/player_pit.gd")
const Ruling = preload("res://drive/racing/ruling.gd")
const Director = preload("res://drive/racing/director.gd")
const Weather = preload("res://drive/racing/weather.gd")
const WeatherStrategy = preload("res://drive/racing/weather_strategy.gd")
const Roster = preload("res://drive/racing/roster.gd")
const CarSpec = Course.CarSpec


class Table:
	var distance := 1
	var full: int
	var order: Array[Standings.Entry] = []
	var field := {}
	var player: Entry.Result
	var position := 0
	var chequered_ms := 0
	var recoveries := 0
	var invalid_laps := 0
	var missing := 0
	var classified := 0

	static func ahead(a: Entry.Result, b: Entry.Result) -> bool:
		if a.ruling.disqualified != b.ruling.disqualified:
			return not a.ruling.disqualified
		if a.laps != b.laps:
			return a.laps > b.laps
		if a.score_ms != b.score_ms:
			return a.score_ms < b.score_ms
		return a.road_place < b.road_place

	static func on_road(a: Standings.Entry, b: Standings.Entry) -> bool:
		if a.queued != b.queued:
			return b.queued
		if a.done and b.done:
			if a.laps != b.laps:
				return a.laps > b.laps
			if a.end_ms != b.end_ms:
				return a.end_ms < b.end_ms
			return a.number < b.number
		if a.progress == b.progress:
			return a.done if a.done != b.done else a.number < b.number
		return a.progress > b.progress

	func rank():
		order.sort_custom(on_road)
		if classified == order.size():
			for i in order.size():
				order[i].road_place = i + 1
			order.sort_custom(ahead)
		position = order.find(player) + 1

	func fastest() -> Entry.Result:
		var best: Entry.Result
		for row: Entry.Result in order:
			if row.ruling.disqualified or not row.best_ms:
				continue
			if (
				not best
				or row.best_ms < best.best_ms
				or (row.best_ms == best.best_ms and row.best_at_ms < best.best_at_ms)
			):
				best = row
		return best

	func crossing(row: Entry.Result, laps: int, ms: int, valid := true):
		if row.done or laps <= row.laps:
			return
		row.record_lap(laps, ms, valid)
		row.laps = laps
		if laps == distance and (not chequered_ms or ms < chequered_ms):
			chequered_ms = ms
		if laps < distance and (not chequered_ms or ms < chequered_ms):
			return
		row.done = true
		row.end_ms = ms
		row.score_ms = row.ruling.classify(ms, laps)
		classified += 1


var course: Course
var car: Car
var player_number: int
var sprint := false
var player: Entry
var performance: int:
	get:
		return course.performance
var cars: Array[Entry] = []
var rivals: Array[Entry] = []
var traffic: Traffic
var contact: Contact
var pit: PlayerPit
var start_tyre := "MEDIUM"
var first_change := "HARD"
var rules := Ruling.Level.STANDARD
var control: Director
var preset := Weather.Mode.DRY
var weather: Weather
var strategy: WeatherStrategy
var footprint := preload("res://drive/tyres.gd").new()
var board: Table
var tick := 0
var time := 0.
var finished: bool:
	get:
		return board.classified == cars.size()


func _init(vehicle: Car, number := Roster.DEFAULT, laps := 1):
	car = vehicle
	course = Course.new(car)
	assert(number in course.track.roster.drivers)
	player_number = number
	sprint = car.track.roster.sprint_laps > 0
	restart(laps)


func restart(laps: int):
	assert(
		(
			laps in [1, 3, course.track.roster.sprint_laps]
			if sprint
			else laps in course.track.distances
		)
	)
	board = Table.new()
	board.distance = laps
	board.full = course.track.roster.sprint_laps if sprint else course.track.full_laps
	var drill := control.drill if control else Director.Drill.OFF
	weather = Weather.new(preset, laps, course.track.widths, course.track.tunnel)
	if weather.wet:
		weather.surface.edges = course.track.surface.edges
	strategy = WeatherStrategy.new(course, weather) if weather.wet else null
	control = Director.new(course, car.assist.pace, drill, weather)
	traffic = Traffic.new(course)
	contact = Contact.new(course)
	tick = 0
	time = 0.
	cars.clear()
	rivals.clear()
	for i in course.grid.size():
		var spec: Dictionary = course.grid[i]
		var entry := Entry.new(
			spec,
			course.track,
			course.slots[i],
			course.indices[i],
			laps,
			spec.number == player_number
		)
		board.field[entry.number] = entry.row
		board.order.append(entry.row)
		cars.append(entry)
		if entry.human:
			player = entry
			if player.row.pit_launch:
				course.sample(player)
				car.pit_start(player.station, player.position, player.axis, player.lane)
			else:
				car.grid_start(course.slots[i], course.indices[i])
				player.read_player(car)
			board.player = player.row
			pit = PlayerPit.new(course, car, player, laps, first_change)
			if weather.wet:
				pit.compounds = Stint.COMPOUNDS
				if preset == Weather.Mode.SHOWERS and laps > 1:
					pit.forecast_stop = mini(laps - 1, floori(.30 * laps) + 1)
				player.stint.contact_patch(weather.surface.sample(player.station, player.lane), 0.)
			choose_start(start_tyre)
		else:
			rivals.append(entry)
	configure_cars()
	select_rules(rules)
	# Keep the declared starting slots until the first racing tick. Two
	# staggered boxes can have nearly identical longitudinal fixes.
	board.position = board.order.find(board.player) + 1


func configure_cars():
	for entry in cars:
		entry.configure_car(course.track, performance)
	car.tune = player.tune


func select_performance(choice: int):
	if tick or choice == performance or choice < 0 or choice >= CarSpec.NAMES.size():
		return
	course.performance = choice as CarSpec.Mode
	course.set_level(car, course.level)
	configure_cars()


func select_rules(level: int):
	if tick or level < 0 or level >= Ruling.LEVELS.size():
		return
	rules = level
	for entry in cars:
		if strategy and not entry.human:
			strategy.prepare(entry)
			entry.row.ruling.configure(level, board.distance, entry.compound, sprint)
			continue
		entry.set_rules(level, board.distance, course.grid)
		if not entry.human:
			course.schedule(entry, board.distance)


func select_weather(choice: int):
	if tick or choice < 0 or choice >= Weather.NAMES.size() or preset == choice:
		return
	preset = choice as Weather.Mode
	start_tyre = Weather.START[choice]
	first_change = Weather.CHANGE[choice]
	restart(board.distance)


func advice() -> String:
	if not strategy or control.suspended or control.phase == Director.Phase.STOPPING:
		return ""
	if pit.available_lap() != player.row.laps + 1:
		return ""
	if strategy.advice and strategy.advice != strategy.recommend(player):
		return ""
	return strategy.advice


func accept_advice() -> bool:
	var choice := advice()
	if not choice:
		return false
	choose_next(choice)
	pit.book(pit.available_lap())
	return true


func choose_start(rubber: String):
	if tick == 0 and rubber in pit.compounds:
		start_tyre = rubber
		player.stint.fit(rubber, true)
		player.row.ruling.configure(rules, board.distance, rubber, sprint)
		player.stint.apply_patch(car.tyres)


func choose_next(rubber: String):
	pit.select(rubber)
	if tick == 0:
		first_change = pit.next_tyre


func advance(delta: float, input: Vector3, digital: bool):
	# Split long display frames before calling the normal car integrator so
	# opponents and the player always meet at the same simulation tick.
	var left := clampf(delta, 0., .125)
	while left > 1.e-10 and not car.stopped and not board.player.done:
		# Give the last tick its fractional remainder in the same call.
		# A separate sub-tick with the same input would requeue an already
		# consumed brake press as a new tap on non-integral refresh rates.
		var step := Car.STEP if car.remainder + left + 1.e-10 >= 2. * Car.STEP else left
		var before := car.running_time
		var previous := car.distance
		if control.suspended:
			car.remainder += step
			if car.remainder + 1.e-10 >= Car.STEP:
				car.remainder -= Car.STEP
				control.wait_tick(cars, time)
			left -= step
			continue
		if player.row.pit:
			car.advance(step, input, digital, null, pit.tick)
		else:
			var cap := car.speed_cap
			car.flag_cap = player.race_limit
			# A blocked lane may require all the available braking force.
			# A red flag calls for a controlled stop even in a bend.
			if player.race_limit == 0. and control.phase != Director.Phase.STOPPING:
				car.speed_cap = 0.
			if pit.locked:
				car.speed_cap = minf(car.speed_cap, player.limit)
			car.advance(step, input, digital)
			car.speed_cap = cap
			car.flag_cap = INF
			if car.stopped and car.crashed:
				control.incident(18., car.station, time)
		if car.running_time > before:
			var tyres := car.tyres
			player.stint.observe(Car.STEP, car.distance - previous, car.speed, tyres)
			tyres.condition = player.stint.grip
			update_field()
		left -= step
	board.rank()


func update_field():
	if not player.row.done and not player.row.pit:
		player.read_player(car)
		pit.approach()
	if tick % 6 == 0:
		if weather.enabled:
			var leader := control.leader(cars)
			# The flag closes strategy, but a lapped car still encounters the
			# water on its own route to the stripe.
			var progress := (
				float(board.distance * course.length) if board.chequered_ms else leader.row.progress
			)
			weather.update(tick, progress, cars)
			if strategy:
				player.stint.apply_patch(car.tyres)
				if not board.chequered_ms:
					if tick % 60 == 0:
						strategy.plan(player, rivals, pit.available_lap())
					control.visibility(leader.station, time)
		control.plan(cars, time, board.chequered_ms > 0)
		control.blue = control.lapping(player, rivals)
		traffic.plan(cars, time)
		car.wake = player.wake
	tick += 1
	time = tick * Car.STEP
	for rival in rivals:
		course.move(rival, time, board.distance)
	contact.solve(traffic.pairs, car, time)
	if not board.chequered_ms and contact.severity > 0.:
		control.incident(contact.severity, contact.scene, time)
	if not player.row.done:
		player.row.ruling.limits(car.outside and not pit.in_lane, player.row.laps + 1, time)
	# The player must still complete the normal sequence of timing gates.
	# First establish the flag for this tick so a lapped finisher either
	# side of it is classified by interpolated time, independent of grid order.
	var crossings: Array[Vector3i] = []
	if not player.row.done and car.lap.number - 1 > player.row.laps:
		var finish := roundi((car.running_time - car.lap.elapsed) * 1000.)
		crossings.append(Vector3i(player.number, car.lap.number - 1, finish))
		if not car.lap.last_valid:
			board.invalid_laps += 1
	for rival in rivals:
		if rival.row.done:
			continue
		check_track_limits(rival)
		var gate := (rival.row.laps + 1) * course.length
		if rival.row.progress >= gate and rival.previous < gate:
			var fraction := inverse_lerp(rival.previous, rival.row.progress, gate)
			var ms := roundi((time - Car.STEP * (1. - fraction)) * 1000.)
			crossings.append(Vector3i(rival.number, rival.row.laps + 1, ms))
	for mark in crossings:
		if (
			not board.chequered_ms
			and not strategy
			and not sprint
			and mark.y == board.distance - 3
			and board.distance >= Stint.SHORT
		):
			# A rival can finish a lap down. Once the leader starts the
			# last three laps, check the local crews' remaining windows.
			if control.leader(cars).number == mark.x:
				course.protect_stops(rivals)
		if mark.y == board.distance:
			board.crossing(
				board.field[mark.x], mark.y, mark.z, mark.x != player_number or car.lap.last_valid
			)
	for mark in crossings:
		board.crossing(
			board.field[mark.x], mark.y, mark.z, mark.x != player_number or car.lap.last_valid
		)
	pit.flag = board.chequered_ms > 0
	control.tick(cars, time, pit.flag)


func check_track_limits(rival: Entry):
	# Use the player's four contact patches on the rare occasion that
	# traffic takes a rival right to the edge. Share one scratch sampler.
	var ruling := rival.row.ruling
	if rival.row.pit or absf(rival.lane) < course.track.widths[int(rival.station)] - .5:
		if ruling.off_since >= 0.:
			ruling.limits(false, rival.row.laps + 1, time)
		return
	footprint.sample(course.track, rival.station, rival.position, rival.axis, rival.lane)
	ruling.limits(footprint.outside, rival.row.laps + 1, time)


func complete(steps: int):
	# Once the player has finished, settle the remaining cars to the flag in
	# bounded chunks. Their clock can move on without altering the player's.
	if not player.row.done:
		return
	for i in steps:
		if finished:
			break
		if control.suspended:
			control.wait_tick(cars, time)
		else:
			update_field()
	board.rank()


func recover() -> bool:
	# Return behind the missed corner, away from moving traffic. Do not
	# advance the clock, hand out a gate or spawn on another car.
	if player.row.pit or player.row.done or control.suspended:
		return false
	var first := car.track.recovery(car.station)
	if car.lap.opening:
		# Hold behind the opening stripe. A pre-start recovery cannot
		# complete a lap, or put the driver in front of their grid box.
		first = mini(course.indices[player.spec.slot - 1], int(car.station))
	elif first == car.track.approach:
		first = 0
	for delta in range(0, 201, 5):
		var s := maxi(0, first - delta)
		var spot := car.track.points[s]
		var free := true
		for rival in rivals:
			if rival.on_track and rival.position.distance_squared_to(spot) < 10. * 10.:
				free = false
				break
		if free:
			car.lap.invalidate()
			car.spawn(s)
			var amount := weather.surface.sample(car.station, car.lateral) if weather.wet else 0.
			player.stint.contact_patch(amount, 0.)
			player.stint.apply_patch(car.tyres)
			pit.cancel()
			contact.crash = false
			contact.last_time = -10.
			board.recoveries += 1
			player.read_player(car)
			player.guard_number = 0
			player.delta_at = INF
			control.plan(cars, time, board.chequered_ms > 0)
			traffic.plan(cars, time)
			board.rank()
			return true
		if not s:
			break
	return false
