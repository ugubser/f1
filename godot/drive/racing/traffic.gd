extends RefCounted
## Rivals plan from the cars that are actually nearby, including the player's
## current position. Decisions run at 20 Hz. Motion and contact run at 120 Hz.
const Entry = preload("res://drive/racing/entry.gd")
const Course = preload("res://drive/racing/course.gd")
const CarSpec = Course.CarSpec
const CLEAR := 2.67
const LENGTH := 6.35
const ALONGSIDE := 9.6
var course: Course
var has_bridge := false
var pairs: Array[Entry] = []
var passes := 0
var defences := 0
var yields := 0


func _init(route: Course):
	course = route
	has_bridge = route.track.Venues.RACES[route.track.id].has("crossing")


func different_decks(a: Entry, b: Entry) -> bool:
	# At Suzuka the circuit crosses itself. At Yas Marina the pit exit
	# passes under Turn 1. Plan-view proximity alone can cause a crash
	# through six metres of concrete. Keep neighbours on a hill together.
	if a.row.pit == b.row.pit and absf(gap(a, b)) < 45.:
		return false
	var road := course.track.road
	var y1 := a.pit_y if a.row.pit else road.line[int(a.station)].y
	var y2 := b.pit_y if b.row.pit else road.line[int(b.station)].y
	return absf(y1 - y2) > 2.


func gap(a: Entry, b: Entry) -> float:
	return wrapf(b.station - a.station, -course.length * .5, course.length * .5)


func tow(a: Entry, b: Entry):
	# One shared slipstream rule. The strongest wake wins. Never add the
	# wakes of a queue, boost a car through a bend or use cars in the pits.
	if a.row.pit or b.row.pit or a.protected or b.protected or minf(a.speed, b.speed) < 40.:
		return
	var lateral := absf(a.lane - b.lane)
	if lateral >= 3.8 or a.axis.dot(b.axis) < .98:
		return
	var d := gap(a, b)
	var distance := absf(d)
	if distance < LENGTH or distance >= 74.:
		return
	var follower := a if d > 0. else b
	var i := int(follower.station)
	if follower.pit_start - follower.row.progress < course.track.pit_approach_distance:
		return
	if course.dry_pace[(i + 65) % course.length] < course.dry_pace[i] - 3.:
		return
	var strength := (1. - smoothstep(12., 74., distance)) * (1. - smoothstep(.8, 3.8, lateral))
	follower.wake = maxf(follower.wake, strength * smoothstep(40., 68., follower.speed))


func plan(cars: Array[Entry], time: float):
	pairs.clear()
	var classic := course.performance == CarSpec.Mode.LEGACY
	for car in cars:
		car.wake = 0.
	for i in cars.size():
		var driver := cars[i]
		if not driver.on_track:
			continue
		for j in range(i):
			var other := cars[j]
			# Both can move at most 5 m before the next proximity check.
			if not other.on_track:
				continue
			var separation := driver.position.distance_squared_to(other.position)
			if has_bridge and separation < 78. * 78. and different_decks(driver, other):
				continue
			if not classic and separation < 78. * 78.:
				tow(driver, other)
			if separation < 22. * 22.:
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
		if course.performance != CarSpec.Mode.LEGACY and driver.speed - front.speed < 7.:
			driver.commit_until += 1.8
		passes += 1
		return


func attack(driver: Entry, front: Entry, ahead: float, braking: bool) -> bool:
	var gain := driver.speed - front.speed
	if course.performance == CarSpec.Mode.LEGACY:
		return (
			(
				front.speed < 8.
				or (driver.speed > 27. and (gain > 1.6 or driver.pace > front.pace + .005))
			)
			and ahead < clampf(17. + 1.65 * gain, 17., 62.)
		)
	# Closing under braking often just means the leading car has reached
	# the braking point first. A stopped car still needs an escape route.
	if front.speed < 1.:
		return ahead < 24.
	if braking or driver.speed < 27. or front.row.pit or front.protected:
		return false
	# A car held at following distance can have a real pace advantage on
	# exit even though the two speeds now match. Compare achievable speeds
	# here, including tyres, without the other driver's traffic cap.
	var target := front.speed if front.human else maxf(front.requested, front.speed)
	var reserve := minf(driver.requested, driver.race_limit) - target
	var held := ahead < 15. and gain > -.3 and reserve > .8 and front.speed > 34.
	return held or (gain > 1.4 and ahead < minf(58., 10. + 2.1 * gain))


func threatened(driver: Entry, rear: Entry, behind: float) -> bool:
	var gain := rear.speed - driver.speed
	if course.performance == CarSpec.Mode.LEGACY:
		return gain > 2. and driver.speed > 34.
	# Never defend against the pit lane, a lapped car or the same
	# concertina effect that made the front car brake earlier.
	return (
		not rear.row.pit
		and not rear.protected
		and absf(rear.row.progress - driver.row.progress) < 40.
		and driver.speed > 42.
		and gain > 3.
		and behind < 7. + 3.8 * gain
	)


func converging(driver: Entry, other: Entry, gap_m: float) -> bool:
	# An exiting car still several lanes away can reach the racing line
	# ahead of us. Reserve braking room before it crosses the blend line.
	# A car that will clear the exit first can continue at racing speed.
	var remaining := course.track.pit_path.length - course.pit_metres(other)
	var exit_speed := course.lane_pace[-1]
	var seconds := remaining / maxf(1., .5 * (other.speed + exit_speed))
	var to_merge := gap_m + course.span - (other.row.progress - other.pit_start)
	return driver.speed * seconds < to_merge + LENGTH + .17 * driver.speed


func choose(driver: Entry, cars: Array[Entry], time: float):
	var station := int(driver.station)
	driver.entry_blocked = false
	var entering := driver.pit_start - driver.row.progress < course.track.pit_approach_distance
	var room := minf(course.track.widths[station] - 1.42, 4.85)
	var band := course.track.lanes[station]
	var queue := course.track.queue_zone
	var narrow := station >= queue.x and station < queue.y
	var classic := course.performance == CarSpec.Mode.LEGACY
	if not classic and queue.x < queue.y:
		narrow = narrow or posmod(queue.x - station, course.length) < 16. + 1.5 * driver.speed
	var braking := false
	var squeeze := false
	if not classic:
		var look := (station + int(clampf(driver.speed * 1.4, 32., 130.))) % course.length
		var speed := course.profile[look]
		var before := course.profile[posmod(station - 18, course.length)]
		var here := course.profile[station]
		braking = speed < here - 3. or before > here + 2. or here < 36.
		# Stagger the field before a tight apex or a narrowing wall, while
		# there is still distance to merge. Do not wait for body contact.
		var corridor := course.track.lanes[look]
		squeeze = course.track.surface.street and minf(corridor.x, corridor.y) < 1.8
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
		var blending := false
		if other.row.pit:
			var j := course.pit_index(other)
			if (
				course.track.surface.street
				and j > course.track.shared_entry_end
				and j < course.track.merge_start
			):
				continue
			if (
				not classic
				and d > 0.
				and j >= course.track.merge_start
				and not course.lane_pace.is_empty()
			):
				blending = converging(driver, other, d)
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
		var clearance := CLEAR
		var alongside := absf(d) < ALONGSIDE
		# After drawing ahead, allow the following driver a reaction gap.
		# Returning immediately can force a sudden stop across their nose
		# when our original lane contains slower traffic.
		if not classic and not entering and d < 0. and absf(lateral) > 2.3:
			alongside = alongside or -d < LENGTH + .24 * other.speed
		if not classic and other.human and not entering:
			# Allow for steering corrections and changing lines. Start making
			# space before a fast approach, not after the front axle arrives.
			clearance += .46
			if d < 0. and -d < 11. + 1.15 * (other.speed - driver.speed):
				alongside = true
		if alongside or (closing_fast and -d < ALONGSIDE + 1.55 * (other.speed - driver.speed)):
			if lateral > .2:
				right = minf(right, other.lane - clearance)
			elif lateral < -.2:
				left = maxf(left, other.lane + clearance)
		# An entrant can be ahead on timing but still alongside a car
		# between it and the pits. Brake until the through car is clear.
		# Two cars pitting together already have an ordered queue.
		var pit_side := entering and not other.row.pit and lateral * course.track.pit_side > 0.
		var crossing := pit_side and other.speed > 3.
		var through := (
			not classic
			and pit_side
			and absf(lateral) > 1.5
			and other.pit_start - other.row.progress > course.track.pit_approach_distance
		)
		var give_way := false
		if through:
			var closing := other.speed - driver.speed
			give_way = crossing and -d < LENGTH + .6 * maxf(0., closing)
			# Check the first part of the turn as well as this instant.
			var ahead_at_turn := d + .35 * closing
			if minf(d, ahead_at_turn) < LENGTH and maxf(d, ahead_at_turn) > -LENGTH:
				driver.entry_blocked = true
		var merging := squeeze and d > LENGTH and absf(lateral) < 4.
		if (
			(d > 0. or give_way)
			and (
				absf(lateral) < clearance
				or crossing
				or blending
				or ((narrow or merging) and other.speed > 1.)
			)
		):
			var buffer := LENGTH + minf(6., .067 * driver.speed)
			if narrow:
				buffer += 2.4
			elif merging:
				buffer += 1.5
			# Allow room to change lanes before the fork.
			if give_way:
				buffer = maxf(buffer, ALONGSIDE + 2.)
			var free := maxf(0., d - buffer)
			var lead_speed := minf(other.speed, course.lane_pace[-1]) if blending else other.speed
			if not classic and other.protected and not driver.protected:
				# The leader can be braking for a local yellow while the
				# follower is still outside the zone. Allow a third of a
				# second of braking at the leader’s current speed.
				var decel := other.braking(lead_speed * lead_speed)
				lead_speed = clampf(other.race_limit, lead_speed - decel / 3., lead_speed)
			var safe := sqrt(pow(maxf(0., lead_speed), 2) + 2. * 12. * free)
			if d < buffer:
				safe = maxf(0., lead_speed + 2.4 * (d - buffer))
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
		if front and attack(driver, front, ahead, braking or squeeze or narrow):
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
			and not braking
			and not squeeze
			and behind > 12.
			and behind < 36.
			and threatened(driver, rear, behind)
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
