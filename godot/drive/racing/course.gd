extends RefCounted
## A race uses the same measured road, grid and pit survey as Drive.
## The timing stripe stays at zero even for a car taking the pit route.
const Track = preload("res://drive/track.gd")
const Car = preload("res://drive/car.gd")
const Entry = preload("res://drive/racing/entry.gd")
const CarSpec = Entry.CarSpec
const Road = preload("res://replay/road.gd")
const LEVELS := ["Club", "Sport", "GP"]
var limit: float
var limit_start: float
var limit_end: float
var lane_pace := PackedFloat32Array()
var track: Track
var length: int
var grid: Array
var boxes := []
var slots: Array[Transform3D] = []
var indices := PackedInt32Array()
var tangent := PackedVector2Array()
var line := PackedFloat32Array()
var inside := PackedFloat32Array()
var dry_pace: PackedFloat32Array
var profile := PackedFloat32Array()
var pit := PackedVector2Array()
var span: float
var level := 0
var performance := CarSpec.Mode.TEAMS


func _init(car: Car):
	track = car.track
	dry_pace = car.assist.pace
	length = track.length
	span = track.pit_path.span
	pit = track.pit_path.points
	limit = track.pit_kmh / 3.6
	limit_start = track.pit_path.distance_at(track.limit_start)
	limit_end = track.pit_path.distance_at(track.limit_end)
	# Monza resolves recorded service coordinates to lane samples below.
	# Keep the source roster intact across rematches and driver changes.
	grid = track.roster.grid.duplicate(true)
	for i in length:
		tangent.append(track.direction(i))
		var target := 0.
		var side := 0.
		for turn in track.turns:
			var to_corner: float = turn[0] - i
			if to_corner < -122.:
				continue
			if to_corner > 0. and side == 0.:
				side = turn[1]
			var offset := 1.75 * (1. - smoothstep(6., 80., absf(to_corner + 24.)))
			offset -= 1.46 * (1. - smoothstep(20., 115., absf(to_corner - 114.)))
			target += turn[1] * offset
		line.append(clampf(target, -2., 2.) * track.line_scale(i))
		inside.append(side if side != 0. else 1.)
	for spec in grid:
		place_start(spec.box)
		for visit in spec.strategy:
			if visit.has("bay"):
				assert(
					(
						visit.bay >= track.road.service_bounds.x
						and visit.bay <= track.road.service_bounds.y
					)
				)
				continue
			var xy: Array = visit.box
			var pos := Track.flat(track.road.world(Vector2(xy[0], xy[1])))
			var best := INF
			for i in range(track.road.service_bounds.x + 9, track.road.service_bounds.y - 8):
				var dist := pit[i].distance_squared_to(pos)
				if dist < best:
					best = dist
					visit.bay = i
	set_level(car, 0)
	if track.surface.street:
		plan_lane(car)


func place_start(box: Dictionary):
	# Each entrant needs a transform. Only cars on the straight
	# contribute to the painted grid, even with twenty cars in the race.
	if box.has("pitIndex"):
		var j := int(box.pitIndex)
		assert(j >= track.limit_end and j < track.pit_path.last and box.releaseMs > 0)
		var axis := track.pit_path.axis_at(j)
		var forward := Vector3(axis.x, 0., axis.y)
		var basis := Basis(forward, Vector3.UP, forward.cross(Vector3.UP))
		slots.append(Transform3D(basis, track.road.line[length + j]))
		indices.append(length + j)
		return
	var point := Road.RoadSample.new()
	if box.has("station"):
		var xy := track.road.session_point(track.road.line[int(box.station)])
		box = {"x": xy.x, "y": xy.y, "offset": box.offset}
	var pose := track.road.pose(Vector2(box.x, box.y), box.offset, point)
	assert(track.on_grid(point.station))
	slots.append(pose)
	boxes.append(box)
	indices.append(point.station)


func plan_lane(car: Car):
	# Project a braking envelope backwards from the pit bends and from
	# the point where the player gets the steering wheel back. The limit
	# ends before the tight exit, so a simple speed cap is insufficient.
	var path := track.pit_path
	lane_pace.resize(pit.size())
	var speed := minf(25., car.assist.pace[track.pit_out])
	for j in range(path.last, -1, -1):
		var a := maxi(0, j - 7)
		var b := mini(path.last, j + 7)
		var u := track.road.tangent(length + a)
		var v := track.road.tangent(length + b)
		var curve := u.angle_to(v) / (path.metres[b] - path.metres[a])
		var cap := sqrt(12. / maxf(.005, curve))
		if j >= track.limit_start and j < track.limit_end:
			cap = minf(cap, limit)
		if j < path.last:
			speed = sqrt(speed * speed + 19. * (path.metres[j + 1] - path.metres[j]))
		speed = minf(speed, cap)
		lane_pace[j] = speed


func pit_speed(j: float) -> float:
	if lane_pace.is_empty():
		return INF
	var k := clampi(int(j), 0, lane_pace.size() - 2)
	return lerpf(lane_pace[k], lane_pace[k + 1], clampf(j - k, 0., 1.))


func approach_speed(left: float, braking: float) -> float:
	var speed := sqrt(limit * limit + 2. * braking * (left + limit_start))
	if not lane_pace.is_empty():
		speed = minf(speed, sqrt(maxf(0., lane_pace[0] * lane_pace[0] + 2. * braking * left)))
	return speed


func set_level(car: Car, selection: int):
	level = selection
	profile = dry_pace.duplicate()
	# Tune only the rivals. All levels obey a speed-dependent braking
	# envelope and finite acceleration. No catch-up or player speed scaling.
	var factor: float = [.965, 1.122, 1.22][level]
	if performance == CarSpec.Mode.LEGACY:
		factor = [.97, 1.075, 1.22][level]
	for i in length:
		profile[i] = minf([88., 91., 94.][level], profile[i] * factor)
	for j in 2 * length:
		var i := length - 1 - j % length
		var v := profile[(i + 1) % length]
		var decel := 13.6 + .00225 * v * v
		profile[i] = minf(profile[i], sqrt(v * v + 2. * decel))


func schedule(driver: Entry, distance: int):
	if driver.row.pit_launch:
		return
	driver.pit_start = INF
	if driver.human or driver.stop_index >= driver.plan.size():
		return
	var visit: Dictionary = driver.plan[driver.stop_index]
	# A blocked fork can move the previous call onto the lap of this
	# stop. Never route a car back to a pit entry it has already passed.
	var lap := maxi(int(visit.lap), driver.row.laps + 1)
	if lap < distance:
		driver.pit_start = (lap - 1) * length + track.pit_in
		driver.box = visit.bay


func protect_stops(rivals: Array[Entry]):
	# A mandatory first stop late in the source race can fall beyond the
	# local flag (e.g. Ocon at Baku). Bring the call forward to the next
	# reachable fork. Leave the recorded plan, bay and chosen tyres intact.
	for rival in rivals:
		if rival.row.done or rival.row.pit or not rival.row.ruling.need_change:
			continue
		if not is_finite(rival.pit_start):
			continue
		var fork := rival.row.laps * length + track.pit_in
		if fork - rival.row.progress <= track.pit_approach_distance:
			fork += length
		rival.pit_start = minf(rival.pit_start, fork)


func pit_index(driver: Entry) -> float:
	return track.pit_path.index_at(pit_metres(driver))


func pit_metres(driver: Entry) -> float:
	return track.pit_path.distance_for(driver.row.progress - driver.pit_start)


## The first regulated frame may have started outside the zone. Include
## the distance covered by the current step, for both human and AI cars.
func regulated(metres: float, before: float, speed: float) -> float:
	if metres < limit_end and metres + .5 * (before + speed) * Car.STEP >= limit_start:
		return minf(speed, limit)
	return speed


func travel_lane(driver: Entry, travel: float):
	var delta := driver.row.progress - driver.pit_start
	driver.row.progress = driver.pit_start + track.pit_path.advance(delta, travel)


func plan_stop(driver: Entry, time: float):
	var j := pit_index(driver)
	if not driver.row.pit:
		driver.entry_lane = driver.lane
		driver.side_push = 0.
	driver.row.pit = true
	driver.move = Entry.Move.PIT
	var visit: Dictionary = driver.plan[driver.stop_index]
	if driver.visits == driver.stop_index and j >= driver.box - .05:
		driver.visits += 1
		driver.speed = 0.
		driver.stopped = true
		driver.service_until = driver.row.ruling.arrive(time) + visit.stationary * .001
	if driver.stopped:
		driver.row.ruling.release_tools(time, driver.row.laps + 1)
	if (
		driver.stopped
		and time >= driver.service_until
		and not driver.held
		and driver.race_limit > 0.
	):
		driver.fit(visit.compound)
		driver.stopped = false
		driver.released_at = time
	if driver.stopped:
		driver.requested = 0.
	elif j < track.limit_start:
		driver.requested = sqrt(limit * limit + 24. * maxf(0., limit_start - pit_metres(driver)))
	elif driver.visits == driver.stop_index:
		var decel := minf(10.5, 13. * driver.stint.grip)
		var left := track.pit_path.distance_at(driver.box) - pit_metres(driver)
		driver.requested = minf(limit, sqrt(maxf(.2, 2. * decel * left)))
	elif j < track.limit_end:
		driver.requested = limit
	else:
		driver.requested = minf(75., profile[int(driver.station)])
	driver.requested = minf(driver.requested, pit_speed(j))
	driver.side_push = move_toward(driver.side_push, 0., Car.STEP * .7)


func pit_offset(driver: Entry, j: float) -> float:
	# Ease in from the approach lane. At the other end the survey returns
	# to centre. Stay on the pit side until clear of race traffic.
	if j < 90.:
		return driver.entry_lane * (1. - smoothstep(0., 70., j))
	if j > track.merge_start:
		return track.merge_lane * smoothstep(track.merge_start, pit.size() - 1., j)
	return track.service_offset * (1. - smoothstep(2., 24., absf(j - driver.box)))


func sample(driver: Entry):
	var s := fposmod(driver.row.progress, length)
	driver.station = s
	var i := int(s)
	var road_axis := tangent[i].lerp(tangent[(i + 1) % length], s - i).normalized()
	driver.tangent = road_axis
	var right := Vector2(-road_axis.y, road_axis.x)
	var center := track.points[i].lerp(track.points[(i + 1) % length], s - i)
	if driver.row.pit:
		var j := clampf(pit_index(driver), 0., pit.size() - 1.001)
		var k := int(j)
		var axis := track.pit_path.axis_at(j)
		# Resolve contact in the lane's frame, even where the race road
		# bends away on the far side of the divider.
		driver.tangent = axis
		var side := Vector2(-axis.y, axis.x)
		driver.offset = pit_offset(driver, j) + driver.side_push
		driver.position = pit[k].lerp(pit[k + 1], j - k) + side * driver.offset
		driver.pit_y = lerpf(
			track.road.line[length + k].y, track.road.line[length + k + 1].y, j - k
		)
		driver.lane = right.dot(driver.position - center)
		var span_m := track.pit_path.distance_at(j + 1.) - track.pit_path.distance_at(j - 1.)
		var slope := (pit_offset(driver, j + 1.) - pit_offset(driver, j - 1.)) / span_m
		var blend := smoothstep(pit.size() - 24., pit.size() - 1., j)
		driver.axis = axis.rotated(atan(slope)).slerp(road_axis, blend)
	else:
		var slip := atan2(driver.side_speed, maxf(1., driver.speed))
		driver.axis = road_axis.rotated(slip)
		if track.surface.street:
			# A shove can exhaust the remaining clearance after planning.
			# Project only the blocked part, including the nose at yaw.
			var room := maxf(0., track.limit(i, driver.lane, driver.axis))
			if absf(driver.lane) > room:
				driver.lane = clampf(driver.lane, -room, room)
				if driver.side_speed * driver.lane > 0.:
					driver.side_speed = 0.
		driver.position = center + right * driver.lane


func move(driver: Entry, time: float, distance: int):
	driver.previous = driver.row.progress
	if not driver.on_track or time < driver.launch:
		return
	var target := profile[int(driver.station)]
	driver.requested = target * driver.pace * sqrt(driver.stint.grip)
	if performance != CarSpec.Mode.LEGACY:
		driver.requested *= driver.tune.speed_scale(target, driver.wake)
	if driver.row.pit_launch:
		driver.row.queued = false
		driver.requested = minf(driver.requested, pit_speed(pit_index(driver)))
	elif driver.row.progress >= driver.pit_start:
		# Missing the entry costs a lap. Keep the planned service and
		# tyre rules intact, even if there is no legal stop left.
		if not driver.row.pit and driver.entry_blocked:
			driver.pit_start += length
			if driver.row.laps + 2 >= distance:
				driver.pit_start = INF
		else:
			plan_stop(driver, time)
	elif driver.pit_start - driver.row.progress < 275.:
		# Slow enough to reach the lane speed before the garages.
		var cap := approach_speed(driver.pit_start - driver.row.progress, 12.)
		driver.requested = minf(driver.requested, cap)
	var before := driver.speed
	driver.accelerate(Car.STEP, [1., 1.08, 1.14][level] * driver.pace)
	if driver.row.pit:
		driver.speed = regulated(pit_metres(driver), before, driver.speed)
	else:
		if track.surface.street:
			var corridor := track.lanes[int(driver.station)]
			driver.target = clampf(driver.target, -corridor.x, corridor.y)
		driver.steer(Car.STEP)
	var old_axis := driver.axis
	var travel := (driver.speed + before) * .5 * Car.STEP
	if driver.row.pit:
		travel_lane(driver, travel)
	else:
		driver.row.progress += travel
	driver.travel += travel
	# Project the fractional part beyond the merge on the main survey on
	# this very tick. Clamping at the lane end would cost one frame of travel.
	if driver.row.pit and driver.row.progress >= driver.pit_start + span:
		driver.row.pit = false
		driver.move = Entry.Move.YIELD
		driver.commit_until = time + 1.
		if driver.row.pit_launch:
			# Leaving the starting queue does not consume a scheduled stop.
			driver.row.pit_launch = {}
		else:
			driver.stop_index += 1
		driver.lane = track.merge_lane + driver.side_push
		driver.target = track.merge_lane
		driver.side_speed = 0.
		schedule(driver, distance)
	sample(driver)
	var angle := old_axis.angle_to(driver.axis)
	driver.yaw -= angle
	driver.bend = lerpf(driver.bend, clampf(-angle / maxf(.02, travel), -.16, .16), .12)
	var v2 := driver.speed * driver.speed
	var longitudinal := (driver.speed - before) / (Car.STEP * (18.4 + .0037 * v2))
	var lateral := driver.bend * v2 / (16.4 + .0053 * v2)
	driver.stint.advance(Car.STEP, travel, driver.speed, longitudinal, lateral, 0.)
