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


class Table:
	var distance := 1
	var order: Array[Standings.Entry] = []
	var field := {}
	var player: Standings.Entry
	var position := 4
	var chequered_ms := 0
	var recoveries := 0
	var invalid_laps := 0
	var missing := 0
	var classified := 0

	static func ahead(a: Standings.Entry, b: Standings.Entry) -> bool:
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
		order.sort_custom(ahead)
		position = order.find(player) + 1

	func crossing(row: Standings.Entry, laps: int, ms: int):
		if row.done or laps <= row.laps:
			return
		row.laps = laps
		if laps == distance and (not chequered_ms or ms < chequered_ms):
			chequered_ms = ms
		if laps < distance and (not chequered_ms or ms < chequered_ms):
			return
		row.done = true
		row.end_ms = ms
		row.score_ms = ms
		classified += 1


var course: Course
var car: Car
var player: Entry
var cars: Array[Entry] = []
var rivals: Array[Entry] = []
var traffic: Traffic
var contact: Contact
var pit: PlayerPit
var start_tyre := "MEDIUM"
var first_change := "HARD"
var board: Table
var tick := 0
var time := 0.
var finished: bool:
	get:
		return board.classified == cars.size()


func _init(vehicle: Car):
	car = vehicle
	course = Course.new(car)
	restart(1)


func restart(laps: int):
	assert(laps in Stint.DISTANCES)
	board = Table.new()
	board.distance = laps
	traffic = Traffic.new(course)
	contact = Contact.new(course)
	tick = 0
	time = 0.
	cars.clear()
	rivals.clear()
	for i in course.grid.size():
		var spec: Dictionary = course.grid[i]
		var entry := Entry.new(spec, course.track, course.slots[i], course.indices[i], laps)
		board.field[entry.number] = entry.row
		board.order.append(entry.row)
		cars.append(entry)
		if entry.human:
			car.grid_start(course.slots[i], course.indices[i])
			player = entry
			player.read_player(car)
			board.player = player.row
			pit = PlayerPit.new(course, car, player, laps, first_change)
			choose_start(start_tyre)
		else:
			course.schedule(entry, laps)
			rivals.append(entry)
	board.rank()


func choose_start(rubber: String):
	if tick == 0 and rubber in Stint.COMPOUNDS:
		start_tyre = rubber
		player.stint.fit(rubber, true)
		car.tyres.condition = player.stint.grip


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
		if player.row.pit:
			car.advance(step, input, digital, null, pit.tick)
		else:
			car.advance(step, input, digital)
		if car.running_time > before:
			var tyres := car.tyres
			var slip := tyres.understeer + absf(tyres.rear_slip) * 4.
			player.stint.advance(
				Car.STEP, car.distance - previous, car.speed, tyres.use_long, tyres.use_lat, slip
			)
			tyres.condition = player.stint.grip
			update_field()
		left -= step
	board.rank()


func update_field():
	if not player.row.done and not player.row.pit:
		player.read_player(car)
		pit.approach()
	if tick % 6 == 0:
		traffic.plan(cars, time)
	tick += 1
	time = tick * Car.STEP
	for rival in rivals:
		course.move(rival, time, board.distance)
	contact.solve(traffic.pairs, car, time)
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
		var gate := (rival.row.laps + 1) * course.length
		if rival.row.progress >= gate and rival.previous < gate:
			var fraction := inverse_lerp(rival.previous, rival.row.progress, gate)
			var ms := roundi((time - Car.STEP * (1. - fraction)) * 1000.)
			crossings.append(Vector3i(rival.number, rival.row.laps + 1, ms))
	for mark in crossings:
		if mark.y == board.distance:
			board.crossing(board.field[mark.x], mark.y, mark.z)
	for mark in crossings:
		board.crossing(board.field[mark.x], mark.y, mark.z)
	pit.flag = board.chequered_ms > 0


func complete(steps: int):
	# Once the player has finished, settle the remaining cars to the flag in
	# bounded chunks. Their clock can move on without altering the player's.
	if not player.row.done:
		return
	for i in steps:
		if finished:
			break
		update_field()
	board.rank()


func recover() -> bool:
	# Return behind the missed corner, away from moving traffic. Do not
	# advance the clock, hand out a gate or spawn on another car.
	if player.row.pit or player.row.done:
		return false
	var first := car.track.recovery(car.station)
	if first == car.track.APPROACH:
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
			car.tyres.condition = player.stint.grip
			pit.cancel()
			contact.crash = false
			contact.last_time = -10.
			board.recoveries += 1
			player.read_player(car)
			traffic.plan(cars, time)
			board.rank()
			return true
		if not s:
			break
	return false
