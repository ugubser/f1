extends RefCounted
## Horizontal contact between oriented car envelopes. Wheel animations and
## ghosts never generate collision bodies. Only the local interactive event
## constructs this solver. Test every 120 Hz step, including on a slow display.
const Entry = preload("res://drive/racing/entry.gd")
const Course = preload("res://drive/racing/course.gd")
const Car = preload("res://drive/car.gd")
# All ten 2024 chassis span −2.764…+2.801 m, up to 1.02 m each side.
const HALF_LENGTH := 2.82
const HALF_WIDTH := 1.035
const RADIUS_SQUARED := 40.
const LEGACY_PASSES := 5
const MAX_PASSES := 32
var course: Course
var count := 0
var rival_hits := 0
var last_code := ""
var last_time := -10.
var closing_speed := 0.
var crash := false
var side := 0.
var severity := 0.
var scene := 0.


func _init(route: Course):
	course = route


static func extent(forward: Vector2, axis: Vector2) -> float:
	return HALF_LENGTH * absf(forward.dot(axis)) + HALF_WIDTH * absf(forward.cross(axis))


static func overlap(a: Entry, b: Entry) -> Vector3:
	var delta := b.position - a.position
	if delta.length_squared() >= RADIUS_SQUARED:
		return Vector3.ZERO
	var depth := INF
	var normal := Vector2.ZERO
	for forward in [a.axis, b.axis]:
		var axis: Vector2 = forward
		for i in 2:
			var distance := delta.dot(axis)
			var penetration := extent(a.axis, axis) + extent(b.axis, axis) - absf(distance)
			if penetration <= 0.:
				return Vector3.ZERO
			if penetration < depth:
				depth = penetration
				normal = axis if distance >= 0. else -axis
			axis = Vector2(-axis.y, axis.x)
	return Vector3(normal.x, normal.y, depth)


func displace(driver: Entry, push: Vector2) -> Vector2:
	# Only the opponents can absorb lengthwise correction. Return the part
	# of a sideways correction blocked by the verge or the barrier.
	var projected := driver.tangent.dot(push)
	var side_push := driver.tangent.cross(push)
	var blocked := 0.
	if driver.row.pit:
		course.travel_lane(driver, projected)
		var target := driver.side_push + side_push
		driver.side_push = clampf(target, -2., 2.)
		blocked = target - driver.side_push
	else:
		driver.row.progress += projected
		var target := driver.lane + side_push
		var room := course.track.surface.edge(int(driver.station), target) + .4
		var limit := course.track.limit(int(driver.station), target, driver.axis)
		room = minf(room, maxf(0., limit))
		driver.lane = clampf(target, -room, room)
		driver.target = driver.lane
		blocked = target - driver.lane
	var unspent := Vector2(-driver.tangent.y, driver.tangent.x) * blocked
	course.sample(driver)
	return unspent


func give_room(driver: Entry, push: Vector2, car: Car):
	if push.is_zero_approx():
		return
	if not driver.human:
		displace(driver, push)
		return
	# If the other car has nowhere left to go, nudge us across the road.
	# Never award progress, change a gate or push through a wall.
	var amount := driver.tangent.cross(push)
	if driver.row.pit:
		# Through the shared fork a rival can still be pinned against the
		# street wall. Adjust the approach line, which fades to the pit
		# centre, without advancing the player or moving a car in service.
		if course.pit_index(driver) > course.track.shared_entry_end:
			return
		var free := maxf(0., course.track.entry_clearance - signf(amount) * driver.entry_lane)
		driver.entry_lane += clampf(amount, -free, free)
		var heading := driver.axis
		course.sample(driver)
		driver.axis = heading
		car.position = driver.position
		car.lateral = driver.lane
		return
	var limit := course.track.limit(int(car.station), amount, driver.axis)
	var room := maxf(0., limit - signf(amount) * car.lateral)
	amount = clampf(amount, -room, room)
	car.position += Vector2(-driver.tangent.y, driver.tangent.x) * amount
	car.lateral += amount
	driver.position = car.position
	driver.lane = car.lateral
	car.tyres.sample(course.track, car.station, car.position, driver.axis, car.lateral)
	car.outside = car.tyres.outside
	if car.outside:
		car.lap.invalidate()


func impulse(driver: Entry, away: Vector2, magnitude: float, car: Car):
	if driver.stopped or (driver.human and driver.row.pit):
		return
	var along := driver.axis.dot(away)
	var side_speed := driver.axis.cross(away) * magnitude
	if driver.human:
		if along < 0.:
			car.speed = maxf(0., car.speed + magnitude * along)
		elif not car.manual_brake and car.speed > 1.:
			car.speed = minf(95., car.speed + along * minf(magnitude, 4.))
		# A side strike deflects the nose. No automatic throttle, rewind,
		# teleport, trigger of a checkpoint or change of the chosen aids.
		car.heading += clampf(side_speed / maxf(15., car.speed), -.095, .095)
		car.speed *= 1. - minf(.12, absf(side_speed) * .015)
		driver.axis = Vector2.from_angle(car.heading)
		driver.speed = car.speed
	else:
		driver.speed = clampf(driver.speed + clampf(along * magnitude, -95., 6.), 0., 96.)
		driver.side_speed = clampf(driver.side_speed + side_speed, -4., 4.)


func review(a: Entry, b: Entry, normal: Vector2, closing: float, time: float):
	# Decide from pre-impact velocities. Don't charge a squeeze, a shared
	# corner, pit traffic, a sideways car or a secondary hit in a pile-up.
	if a.row.pit or b.row.pit or a.row.done or b.row.done:
		return
	var fresh := time >= maxf(a.row.ruling.excused_until, b.row.ruling.excused_until)
	a.row.ruling.excused_until = time + .85
	b.row.ruling.excused_until = time + .85
	if not fresh:
		return
	if closing > severity:
		severity = closing
		scene = a.station
	var sign_a := a.tangent.dot(normal)
	var front := b if sign_a > 0. else a
	var rear := a if front == b else b
	if closing < 8. or absf(sign_a) < .88 or time < 3.:
		return
	if front.axis.dot(rear.axis) < .94 or rear.axis.dot(rear.tangent) < .93:
		return
	if absf(front.lane - rear.lane) > 1.35 or front.speed < 4. or rear.speed < front.speed + 7.:
		return
	# Keep the physical impact and the caution. If the limiter is already
	# demanding full braking from the following car, it has no more input
	# available to prevent contact in a neutralised queue.
	if (
		course.performance != Course.CarSpec.Mode.LEGACY
		and front.protected
		and rear.protected
		and rear.speed >= rear.race_limit + Car.FULL_LIMIT_BRAKE
	):
		return
	rear.row.ruling.contact(front.row.code, closing, rear.row.laps + 1, time)


func resolve(a: Entry, b: Entry, hit: Vector3, car: Car, time: float):
	var normal := Vector2(hit.x, hit.y)
	var closing := (a.axis * absf(a.speed) - b.axis * absf(b.speed)).dot(normal)
	review(a, b, normal, closing, time)
	var player := a.human or b.human
	var shift := (hit.z + .015) * (1. if player else .5)
	if not a.human:
		give_room(b, -displace(a, -normal * shift), car)
	if not b.human:
		give_room(a, -displace(b, normal * shift), car)
	if closing > .0:
		var force := closing * .59
		impulse(a, -normal, force, car)
		impulse(b, normal, force, car)
	if not player:
		if time >= maxf(a.touching_until, b.touching_until):
			rival_hits += 1
		a.touching_until = time + .35
		b.touching_until = time + .35
		return
	var other := b if a.human else a
	if time >= other.player_touch_until:
		count += 1
		last_time = time
		last_code = other.row.code
		closing_speed = maxf(0., closing)
		car.impact_speed = maxf(car.impact_speed, closing_speed)
		var to_other := normal if a.human else -normal
		side = Vector2.from_angle(car.heading).cross(to_other)
	other.player_touch_until = time + .45
	if closing > 18. and not crash and not (a.human and a.row.pit or b.human and b.row.pit):
		crash = true
		car.impact_speed = maxf(car.impact_speed, closing)
		car.halt(true)


func solve(pairs: Array[Entry], car: Car, time: float):
	severity = 0.
	# A correction travels down a queue and back when the first car can't
	# move. Leave enough passes for a six-car squeeze. Normal pairs settle
	# in one or two passes. Preserve the original limit in existing seasons.
	var classic := course.performance == Course.CarSpec.Mode.LEGACY
	for iteration in LEGACY_PASSES if classic else MAX_PASSES:
		var changed := false
		for k in range(0, pairs.size(), 2):
			var a := pairs[k]
			var b := pairs[k + 1]
			if not a.on_track or not b.on_track:
				continue
			var hit := overlap(a, b)
			if hit.z > .0001:
				resolve(a, b, hit, car, time)
				changed = true
		if not changed:
			break
