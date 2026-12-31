extends RefCounted
## The optional player stop uses the same survey, timing stripe and service
## apron as the rest of the field. The driver always owns the accelerator.
const Car = preload("res://drive/car.gd")
const Course = preload("res://drive/racing/course.gd")
const Entry = preload("res://drive/racing/entry.gd")
const Stint = preload("res://drive/racing/stint.gd")
const DECISION_DISTANCE := 140.
const STEP := Car.STEP


class Visit:
	var lap: int
	var arrival: String
	var departure: String
	var remaining: int
	var in_time: float
	var box_time := 0.
	var work_time := 0.
	var release_time := 0.
	var out_time := 0.
	var fitted := false


var car: Car
var course: Course
var driver: Entry
var distance: int
var next_tyre: String
var compounds := Stint.SLICKS
var forecast_stop := 0
var service_seconds: float
var visits: Array[Visit] = []
var visit: Visit
var requested := 0
var locked := false
var entry_axis: Vector2
var flag := false
var launching: bool:
	get:
		return not driver.row.pit_launch.is_empty()
var in_lane: bool:
	get:
		return driver.row.pit
var index: float:
	get:
		return course.pit_index(driver) if in_lane else 0.
var limited: bool:
	get:
		return in_lane and index >= course.track.limit_start and index < course.track.limit_end
var service_left: float:
	get:
		return maxf(0., driver.service_until - car.running_time) if driver.stopped else 0.
var penalty_left: float:
	get:
		return maxf(0., visit.work_time - car.running_time) if driver.stopped else 0.
var clear_to_go: bool:
	get:
		return (
			visit != null
			and visit.fitted
			and driver.race_limit > 0.
			and (not driver.stopped or not driver.held)
		)


func _init(route: Course, vehicle: Car, human: Entry, laps: int, change: String):
	course = route
	car = vehicle
	driver = human
	distance = laps
	next_tyre = change
	# A retirement can leave the driver with no observed stop. Use the
	# teammate's surveyed garage without inventing a historical visit.
	var stops: Array = driver.spec.strategy
	if stops.is_empty():
		for other in course.grid:
			if other.chassis == driver.spec.chassis and other.strategy:
				stops = other.strategy
				break
	assert(not stops.is_empty())
	var service: Dictionary = stops[0]
	driver.box = service.bay
	# A long repair or penalty in the source race does not belong to us.
	service_seconds = clampf(service.stationary * .001, 2., 3.4)
	locked = launching


func can_plan() -> bool:
	return not locked or (launching and car.running_time == 0.)


func available_lap() -> int:
	if not can_plan() or flag or driver.row.done:
		return 0
	# Once past the decision point the car needs another lap to approach
	# the limiter safely. A crossing on the final lap ends the race.
	var lap := (
		car.lap.number
		+ int(
			(
				driver.row.progress
				>= (car.lap.number - 1) * course.length + course.track.pit_in - DECISION_DISTANCE
			)
		)
	)
	return lap if lap < distance else 0


func toggle() -> bool:
	if not can_plan():
		return false
	book(0 if requested else available_lap())
	return requested > 0


func suggested_lap() -> int:
	if forecast_stop:
		return forecast_stop
	return (
		clampi(roundi(.72 * driver.stint.estimate_laps()), 1, distance - 1) if distance > 1 else 0
	)


func book(lap: int):
	if not can_plan() or lap < 0 or lap >= distance:
		return
	if lap and (not available_lap() or lap < available_lap()):
		return
	requested = lap
	if not launching:
		driver.pit_start = (
			(requested - 1) * course.length + course.track.pit_in if requested else INF
		)


func select(rubber: String):
	if can_plan() and rubber in compounds:
		next_tyre = rubber


func approach():
	if in_lane or not requested:
		return
	var left := driver.pit_start - driver.row.progress
	if flag or car.wrong_way or car.lap.number > requested or left < -1.:
		cancel()
		return
	if left > DECISION_DISTANCE:
		return
	locked = true
	car.speed_cap = course.approach_speed(left, 11.)
	if left > 0.:
		return
	# Don't award a gate or recover a car by projecting it into the pits.
	if (
		driver.previous >= driver.pit_start
		or car.lap.next != car.lap.gates.size()
		or car.outside
		or driver.axis.dot(driver.tangent) < .6
	):
		cancel()
		return
	entry_axis = driver.axis
	driver.entry_lane = driver.lane
	driver.row.pit = true
	driver.side_push = 0.
	driver.speed = car.speed
	driver.limit = 100.
	driver.held = false
	driver.stopped = false
	driver.move = Entry.Move.PIT
	car.speed_cap = INF
	car.assist.reset(0.)
	car.tyres.pit_surface()
	visit = Visit.new()
	visit.lap = requested
	visit.arrival = driver.compound
	visit.departure = next_tyre
	visit.in_time = car.running_time
	visits.append(visit)
	course.sample(driver)
	driver.axis = entry_axis
	car.position = driver.position
	car.lateral = driver.lane


func cancel():
	locked = false
	requested = 0
	driver.pit_start = INF
	car.speed_cap = INF


func speed_limit(metres: float) -> float:
	var path := course.track.pit_path
	var cap := course.pit_speed(path.index_at(metres))
	if metres < course.limit_start:
		var left := course.limit_start - metres
		return minf(cap, sqrt(course.limit * course.limit + 22. * left))
	if visit and not visit.fitted:
		var remaining := path.distance_at(driver.box) - metres
		return minf(cap, minf(course.limit, sqrt(maxf(.01, 18. * remaining))))
	if metres < course.limit_end:
		return minf(cap, course.limit)
	return minf(cap, 66.)


func drive(input: Vector3) -> float:
	# Anticipate the following tick so we cross the white line at the limit or
	# below. Never add speed to keep up with a target or to reach the box.
	var metres := course.pit_metres(driver)
	var cap := minf(driver.limit, speed_limit(metres + car.speed * STEP))
	if not limited:
		cap = maxf(cap, car.speed - 15. * STEP)
	if driver.race_limit < cap:
		cap = minf(cap, maxf(driver.race_limit, car.speed - 12. * STEP))
	var margin := cap - car.speed
	var command := input
	car.assist.brake_request = smoothstep(.0, .22, -margin) * .48
	car.assist.limiting = margin < 1.5
	command.y *= lerpf(.23, 1., smoothstep(0., 1.5, margin))
	command.z = maxf(command.z, car.assist.brake_request)
	car.update_pedals(input, command)
	var old := car.speed
	car.speed = clampf(old + car.acceleration(0.) * STEP, 0., cap)
	car.speed = course.regulated(metres, old, car.speed)
	var travel := (old + car.speed) * .5 * STEP
	if visit and not visit.fitted:
		var remaining := course.track.pit_path.distance_at(driver.box) - metres
		if travel >= remaining - .0001:
			travel = maxf(0., remaining)
			visit.box_time = car.running_time + STEP
			visit.work_time = driver.row.ruling.arrive(visit.box_time)
			visit.remaining = driver.stint.remaining
			driver.stopped = true
			driver.service_until = visit.work_time + service_seconds
			car.speed = 0.
			car.throttle = 0.
			car.brake = 1.
			car.returning_power = true
	return travel


func service(input: Vector3):
	car.assist.brake_request = 1.
	car.assist.limiting = true
	car.update_pedals(input, Vector3.BACK)
	driver.row.ruling.release_tools(car.running_time, car.lap.number)
	if service_left > .000001:
		return
	if not visit.fitted:
		visit.fitted = true
		driver.fit(visit.departure)
		driver.visits += 1
		next_tyre = visit.arrival
	# Keep checking for traffic while the driver holds the brake or idles.
	# An earlier gap may have closed by the time power is requested.
	if clear_to_go and input.y > 0. and input.z <= 0.:
		driver.stopped = false
		visit.release_time = car.running_time


func tick(input: Vector3):
	driver.previous = driver.row.progress
	# The release delay counts towards race time. Stay in the actual queue
	# until the exit opens. A launch never enters the service state machine.
	if driver.row.queued:
		if car.running_time + STEP < driver.launch:
			car.running_time += STEP
			car.lap.advance(car.station, car.station, course.length, STEP, true)
			return
		driver.row.queued = false
	var axis := driver.axis
	if driver.stopped:
		service(input)
	var travel := 0. if driver.stopped else drive(input)
	course.travel_lane(driver, travel)
	driver.speed = car.speed
	car.distance += travel
	car.running_time += STEP
	# The guided lane selects the correct gear for the limiter and release.
	# The driver's chosen transmission is still active after the merge.
	car.update_engine(true)
	if driver.row.progress >= driver.pit_start + course.span:
		driver.row.pit = false
		driver.stop_index = driver.visits
		driver.lane = course.track.merge_lane
		driver.side_speed = 0.
		driver.limit = 100.
		driver.move = Entry.Move.LINE
		car.assist.reset(driver.lane)
		car.tyres.reset()
		if launching:
			driver.row.pit_launch = {}
			locked = false
			book(requested)
		else:
			visit.out_time = car.running_time
			cancel()
	course.sample(driver)
	if in_lane and index < 24.:
		driver.axis = entry_axis.slerp(driver.axis, smoothstep(0., 24., index))
	var turn := axis.angle_to(driver.axis)
	car.yaw -= turn
	car.curvature = lerpf(car.curvature, clampf(-turn / maxf(.02, travel), -.13, .13), .15)
	car.steer = clampf(-car.curvature / car.tyres.steering_limit(car.speed * car.speed), -1., 1.)
	car.heading = driver.axis.angle()
	car.position = driver.position
	car.lateral = driver.lane
	car.lap.advance(car.station, driver.station, course.length, STEP, true)
	car.station = driver.station
	if not in_lane:
		car.tyres.sample(course.track, car.station, car.position, driver.axis, car.lateral)
	car.impact_time = maxf(0., car.impact_time - STEP)
