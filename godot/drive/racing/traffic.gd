extends RefCounted
## Rivals plan from the cars that are actually nearby, including the player's
## current position. Decisions run at 20 Hz. Motion and contact run at 120 Hz.
const Entry = preload("res://drive/racing/entry.gd")
const Course = preload("res://drive/racing/course.gd")
const CLEAR := 2.67
const LENGTH := 6.35
var course: Course
var pairs: Array[Entry] = []
var passes := 0
var defences := 0
var yields := 0


func _init(route: Course):
	course = route


func gap(a: Entry, b: Entry) -> float:
	return wrapf(b.station - a.station, -course.length * .5, course.length * .5)


func plan(cars: Array[Entry], time: float):
	pairs.clear()
	for i in cars.size():
		var driver := cars[i]
		if not driver.on_track:
			continue
		for j in range(i):
			var other := cars[j]
			# Both can move at most 5 m before the next proximity check.
			if other.on_track and driver.position.distance_squared_to(other.position) < 22. * 22.:
				pairs.append(driver)
				pairs.append(other)
		if not driver.human:
			choose(driver, cars, time)


func available(driver: Entry, cars: Array[Entry], lane: float) -> bool:
	for other in cars:
		if other == driver or not other.on_track:
			continue
		var d := gap(driver, other)
		if d < -12. - maxf(0., other.speed - driver.speed) * .6 or d > 15.:
			continue
		if absf(other.lane - lane) < CLEAR:
			return false
		if (other.lane - driver.lane) * (other.lane - lane) < 0.:
			return false
	return true


func overtake(driver: Entry, cars: Array[Entry], front: Entry, room: float, time: float):
	var sign_side := course.inside[int(driver.station)]
	# Choose the short side if already partly alongside, then try the
	# inside of the bend. Never jump across a car occupying that corridor.
	if absf(driver.lane - front.lane) > .45:
		sign_side = signf(driver.lane - front.lane)
	for direction in [sign_side, -sign_side]:
		var desired: float = clampf(front.lane + direction * 3.25, -room, room)
		if absf(desired - front.lane) < CLEAR or not available(driver, cars, desired):
			continue
		driver.target = desired
		driver.move = Entry.Move.PASS
		driver.commit_until = time + 2.4
		passes += 1
		return


func choose(driver: Entry, cars: Array[Entry], time: float):
	var station := int(driver.station)
	var room := minf(course.track.widths[station] - 1.42, 4.85)
	var front: Entry
	var rear: Entry
	var ahead := 74.
	var behind := 54.
	var left := -room
	var right := room
	var limit := 100.
	for other in cars:
		if other == driver or not other.on_track:
			continue
		var d := gap(driver, other)
		if d < -54. or d > 135.:
			continue
		var lateral := other.lane - driver.lane
		if absf(d) < 9.6:
			# Leave a car's width until the other axle has cleared us.
			if lateral > .2:
				right = minf(right, other.lane - CLEAR)
			elif lateral < -.2:
				left = maxf(left, other.lane + CLEAR)
		if d > 0. and absf(lateral) < CLEAR:
			var buffer := LENGTH + minf(6., .067 * driver.speed)
			var free := maxf(0., d - buffer)
			var safe := sqrt(pow(maxf(0., other.speed), 2) + 2. * 12. * free)
			if d < buffer:
				safe = maxf(0., other.speed + 2.4 * (d - buffer))
			limit = minf(limit, safe)
			if d < ahead:
				ahead = d
				front = other
		elif d < -6. and -d < behind and absf(lateral) < 5.:
			behind = -d
			rear = other
	driver.limit = limit
	if driver.row.pit:
		# At the blend line wait for a car already on the racing surface.
		if course.pit_index(driver) > 800. and rear and rear.speed > driver.speed + 4.:
			driver.limit = minf(limit, 38.)
		return
	if driver.row.done:
		driver.target = driver.lane
		return
	if driver.pit_start - driver.row.progress < 195.:
		driver.target = clampf(0., left, right) if left < right else driver.lane
		return
	if time >= driver.commit_until:
		driver.move = Entry.Move.LINE
		driver.target = course.line[station] + driver.line_bias
		var closing := (
			front
			and (
				front.speed < 8.
				or (
					driver.speed > 27.
					and (driver.speed > front.speed + 1.6 or driver.pace > front.pace + .005)
				)
			)
		)
		if closing and ahead < clampf(17. + 1.65 * (driver.speed - front.speed), 17., 62.):
			overtake(driver, cars, front, room, time)
		elif rear and rear.row.progress > driver.row.progress + course.length * .5 and behind < 40.:
			driver.target = -course.inside[station] * minf(room, 3.6)
			driver.move = Entry.Move.YIELD
			driver.commit_until = time + 1.9
			yields += 1
		elif (
			rear
			and behind > 12.
			and behind < 36.
			and rear.speed > driver.speed + 2.
			and driver.speed > 34.
			and time > driver.defend_after
		):
			var line := course.inside[station] * minf(room, 2.65)
			if available(driver, cars, line):
				driver.move = Entry.Move.DEFEND
				driver.target = line
				driver.commit_until = time + 1.65
				driver.defend_after = time + 9.
				defences += 1
	if driver.move == Entry.Move.YIELD:
		driver.limit = minf(driver.limit, driver.requested * .89)
	if left > right:
		# Hold the current corridor in a squeeze. Only a car ahead can
		# constrain speed. Slowing for a car behind can deadlock a whole pack.
		driver.target = clampf(driver.lane, -room, room)
	else:
		driver.target = clampf(driver.target, left, right)
