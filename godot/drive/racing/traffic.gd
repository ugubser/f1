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
		if driver.row.pit:
			lane_plan(driver, cars)
			continue
		if driver.human:
			driver.limit = 100.
		else:
			choose(driver, cars, time)
		if driver.pit_start - driver.row.progress < 195.:
			queue_for_entry(driver, cars)


func queue_for_entry(driver: Entry, cars: Array[Entry]):
	# Two cars can be safely alongside on the straight but have to merge
	# into one pit lane. Establish their order before the turn, while
	# there's still room to brake. Include a car already past the fork.
	var left := driver.pit_start - driver.row.progress
	var buffer := LENGTH + .11 * driver.speed
	for other in cars:
		if other == driver or not other.on_track:
			continue
		var delta := left - (other.pit_start - other.row.progress)
		if delta < 0. or delta > 100. or (delta == 0. and driver.number < other.number):
			continue
		var free := delta - buffer
		var cap := maxf(0., other.speed + 1.8 * free)
		if free > 0.:
			cap = sqrt(other.speed * other.speed + 18. * free)
		driver.limit = minf(driver.limit, cap)


func lane_plan(driver: Entry, cars: Array[Entry]):
	var j := course.pit_index(driver)
	var approach := course.track.merge_start - 105.
	driver.held = false
	driver.limit = 100.
	for other in cars:
		if other == driver or not other.on_track:
			continue
		var d := gap(driver, other)
		if d < -105. or d > 130.:
			continue
		if not other.row.pit:
			if j < approach and j > 100.:
				continue
			# Slow while we still have room on the exit road. Give cars
			# approaching on the pit side time to clear the blend line.
			if (
				j > approach
				and d <= 0.
				and other.lane * course.track.pit_side > .6
				and other.speed > driver.speed + 2.
			):
				if -d < 12. + 2.1 * (other.speed - driver.speed):
					driver.limit = minf(driver.limit, 38.)
			if absf(other.lane - driver.lane) > CLEAR:
				continue
		else:
			# Protect the path out of the bay. A car queuing for this same
			# box must wait behind us, so it cannot also block our release.
			var next_index := course.pit_index(other)
			if not course.track.pit_path.uniform:
				d = course.pit_metres(other) - course.pit_metres(driver)
			var offset := course.pit_offset(driver, next_index)
			# Adjacent service paths diverge then cross again. Keep their
			# order through the two turns, even during a momentary gap.
			var shared := absf(other.box - driver.box) < 22.
			# A just-serviced teammate can be stationary *behind* the
			# box, waiting for us to pull out. Only approaching traffic
			# gets release priority. Forward separation still applies.
			if driver.stopped and not shared and not other.stopped and other.speed > .5 and d < 8.:
				var through := other.visits > other.stop_index or other.box > driver.box + 20.
				if through and d > -maxf(8., other.speed * 2.2):
					driver.held = true
			# A moving car leaving the bay will return to the fast lane.
			# Reserve its corridor before its nose swings into our path.
			var leaving := other.visits > other.stop_index and not other.stopped
			if not shared and not leaving and absf(other.offset - offset) > CLEAR + .85:
				continue
		if d <= 0.:
			continue
		var free := d - LENGTH - minf(4., .10 * driver.speed)
		var ahead := maxf(0., other.speed)
		var decel := minf(10., 12. * driver.stint.grip)
		var safe := sqrt(ahead * ahead + 2. * decel * maxf(0., free))
		if free < 0.:
			safe = maxf(0., ahead + 2.4 * free)
		driver.limit = minf(driver.limit, safe)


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
	var station := int(driver.station)
	if not course.track.can_pass(station) and front.speed > 1.:
		return
	var sign_side := course.inside[station]
	# Choose the short side if already partly alongside, then try the
	# inside of the bend. Never jump across a car occupying that corridor.
	if absf(driver.lane - front.lane) > .45:
		sign_side = signf(driver.lane - front.lane)
	for direction in [sign_side, -sign_side]:
		# Leave the pit side clear on the approach
		# when passing a car that has committed to a stop.
		if (
			direction * course.track.pit_side > 0.
			and absf(front.pit_start - front.row.progress) < 210.
		):
			continue
		var desired: float = clampf(front.lane + direction * 3.25, -room, room)
		if course.track.surface.street:
			var band := course.track.lanes[station]
			desired = clampf(desired, -band.x, band.y)
		if absf(desired - front.lane) < CLEAR or not available(driver, cars, desired):
			continue
		driver.target = desired
		driver.move = Entry.Move.PASS
		driver.commit_until = time + 2.4
		passes += 1
		return


func choose(driver: Entry, cars: Array[Entry], time: float):
	var station := int(driver.station)
	var entering := driver.pit_start - driver.row.progress < course.track.pit_approach_distance
	var room := minf(course.track.widths[station] - 1.42, 4.85)
	var band := course.track.lanes[station]
	var queue := course.track.queue_zone
	var narrow := station >= queue.x and station < queue.y
	var front: Entry
	var rear: Entry
	var ahead := 74.
	var behind := 54.
	var left := -band.x if course.track.surface.street else -room
	var right := band.y if course.track.surface.street else room
	var limit := 100.
	for other in cars:
		if other == driver or not other.on_track:
			continue
		var d := gap(driver, other)
		if d < -54. or d > 135.:
			continue
		if other.row.pit and course.track.surface.street:
			var j := course.pit_index(other)
			if j > course.track.shared_entry_end and j < course.track.merge_start:
				continue
		var lateral := other.lane - driver.lane
		if absf(other.pit_start - other.row.progress) < 170. and d > -15. and d < 100.:
			if driver.pit_start - driver.row.progress > 230.:
				if course.track.pit_side < 0. and driver.lane > other.lane - CLEAR:
					left = maxf(left, minf(room, other.lane + CLEAR))
				elif course.track.pit_side > 0. and driver.lane < other.lane + CLEAR:
					right = minf(right, maxf(-room, other.lane - CLEAR))
		# Keep a clear corridor when a faster car will draw alongside
		# during our lane change, including when giving up a defence.
		var closing_fast := d < -9.6 and absf(lateral) > 1.5 and other.speed > driver.speed + 3.
		if absf(d) < 9.6 or (closing_fast and -d < 9.6 + 1.55 * (other.speed - driver.speed)):
			if lateral > .2:
				right = minf(right, other.lane - CLEAR)
			elif lateral < -.2:
				left = maxf(left, other.lane + CLEAR)
		# Stay behind traffic occupying the side we need to cross to pit.
		var crossing := (
			entering
			and not other.row.pit
			and lateral * course.track.pit_side > 0.
			and other.speed > 3.
		)
		if d > 0. and (absf(lateral) < CLEAR or crossing or (narrow and other.speed > 1.)):
			var buffer := LENGTH + minf(6., .067 * driver.speed)
			if narrow:
				buffer += 2.4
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
	if driver.row.done:
		driver.target = driver.lane
		return
	if entering:
		# Take the approach line only if the space is clear. The same
		# side-by-side and closing-speed guards apply through the fork.
		var approach := course.track.pit_approach_lane
		driver.target = clampf(approach, left, right) if left < right else driver.lane
		return
	if driver.protected:
		driver.move = Entry.Move.LINE
		driver.commit_until = time
		driver.target = (
			clampf(course.line[station] * .4, left, right) if left < right else driver.lane
		)
		# Only leave the queue to clear a visibly stranded car.
		if front and front.speed < 1. and ahead < 24. and driver.race_limit > 3.:
			overtake(driver, cars, front, room, time)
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
		elif (
			rear
			and not narrow
			and rear.row.progress > driver.row.progress + course.length * .5
			and behind < 40.
		):
			driver.target = -course.inside[station] * minf(room, 3.6)
			driver.move = Entry.Move.YIELD
			driver.commit_until = time + 1.9
			yields += 1
		elif (
			rear
			and course.track.can_pass(station)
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
