extends RefCounted
## A race uses the same measured Monza road, grid and pit survey as Drive.
## The timing stripe stays at zero even for a car taking the longer pit route.
const Monza = preload("res://drive/monza.gd")
const Car = preload("res://drive/car.gd")
const Entry = preload("res://drive/racing/entry.gd")
const Road = preload("res://replay/road.gd")
const EVENT := "res://art/monza/opponents.json"
const LEVELS := ["Club", "Sport", "GP"]
const PIT_IN := 5480
const PIT_OUT := 661
const MERGE_LANE := 3.45
const LIMIT := 80. / 3.6
const LIMIT_START := 141.
const LIMIT_END := 624.
var track: Monza
var length: int
var grid: Array
var boxes := []
var slots: Array[Transform3D] = []
var indices := PackedInt32Array()
var tangent := PackedVector2Array()
var line := PackedFloat32Array()
var inside := PackedFloat32Array()
var profile := PackedFloat32Array()
var pit := PackedVector2Array()
var span: float
var level := 0


func _init(car: Car):
	track = car.track
	length = track.length
	span = length - PIT_IN + PIT_OUT
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(EVENT))
	assert(data.session == 9590 and data.grid.size() == 20)
	grid = data.grid
	for i in length:
		tangent.append(track.direction(i))
		var target := 0.
		var side := 0.
		for turn in Monza.TURNS:
			var to_corner: float = turn[0] - i
			if to_corner < -122.:
				continue
			if to_corner > 0. and side == 0.:
				side = turn[1]
			var offset := 1.75 * (1. - smoothstep(6., 80., absf(to_corner + 24.)))
			offset -= 1.46 * (1. - smoothstep(20., 115., absf(to_corner - 114.)))
			target += turn[1] * offset
		line.append(clampf(target, -2., 2.))
		inside.append(side if side != 0. else 1.)
	for i in range(length, track.road.line.size()):
		pit.append(Monza.flat(track.road.line[i]))
	assert(pit[0].distance_to(track.points[PIT_IN]) < .1)
	assert(pit[-1].distance_to(track.points[PIT_OUT]) < .1)
	for spec in grid:
		var point := Road.RoadSample.new()
		var box: Dictionary = spec.box
		var pose := track.road.pose(Vector2(box.x, box.y), box.offset, point)
		assert(point.station > 85 and point.station < 300)
		slots.append(pose)
		boxes.append(box)
		indices.append(point.station)
		for visit in spec.strategy:
			var xy: Array = visit.box
			var pos := Monza.flat(track.road.world(Vector2(xy[0], xy[1])))
			var best := INF
			for i in range(track.road.service_bounds.x + 9, track.road.service_bounds.y - 8):
				var dist := pit[i].distance_squared_to(pos)
				if dist < best:
					best = dist
					visit.bay = i
	set_level(car, 0)


func set_level(car: Car, selection: int):
	level = selection
	profile = car.assist.pace.duplicate()
	# Tune only the rivals. All levels obey a speed-dependent braking
	# envelope and finite acceleration. No catch-up or player speed scaling.
	var factor: float = [.97, 1.075, 1.22][level]
	for i in length:
		profile[i] = minf([88., 91., 94.][level], profile[i] * factor)
	for j in 2 * length:
		var i := length - 1 - j % length
		var v := profile[(i + 1) % length]
		var decel := 13.6 + .00225 * v * v
		profile[i] = minf(profile[i], sqrt(v * v + 2. * decel))


func schedule(driver: Entry, distance: int):
	driver.pit_start = INF
	if driver.human or driver.stop_index >= driver.plan.size():
		return
	var visit: Dictionary = driver.plan[driver.stop_index]
	if visit.lap < distance:
		driver.pit_start = (visit.lap - 1) * length + PIT_IN
		driver.box = visit.bay


func pit_index(driver: Entry) -> float:
	return (driver.row.progress - driver.pit_start) / span * (pit.size() - 1)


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
	elif j < LIMIT_START:
		driver.requested = sqrt(LIMIT * LIMIT + 24. * (LIMIT_START - j))
	elif driver.visits == driver.stop_index:
		var decel := minf(10.5, 13. * driver.stint.grip)
		driver.requested = minf(LIMIT, sqrt(maxf(.2, 2. * decel * (driver.box - j))))
	elif j < LIMIT_END:
		driver.requested = LIMIT
	else:
		driver.requested = minf(75., profile[int(driver.station)])
	driver.side_push = move_toward(driver.side_push, 0., Car.STEP * .7)


func pit_offset(driver: Entry, j: float) -> float:
	# Ease in from the approach lane. At the other end the survey returns
	# to centre. Stay right until the car is clear to join race traffic.
	if j < 90.:
		return driver.entry_lane * (1. - smoothstep(0., 70., j))
	if j > 850.:
		return MERGE_LANE * smoothstep(850., pit.size() - 1., j)
	return track.road.box_distance * (1. - smoothstep(2., 24., absf(j - driver.box)))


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
		var axis := pit[maxi(0, k - 3)].direction_to(pit[mini(pit.size() - 1, k + 3)])
		var side := Vector2(-axis.y, axis.x)
		driver.offset = pit_offset(driver, j) + driver.side_push
		driver.position = pit[k].lerp(pit[k + 1], j - k) + side * driver.offset
		driver.pit_y = lerpf(
			track.road.line[length + k].y, track.road.line[length + k + 1].y, j - k
		)
		driver.lane = right.dot(driver.position - center)
		var slope := (pit_offset(driver, j + 1.) - pit_offset(driver, j - 1.)) * .5
		driver.axis = axis.rotated(atan(slope)).slerp(road_axis, smoothstep(920., 943., j))
	else:
		var slip := atan2(driver.side_speed, maxf(1., driver.speed))
		driver.axis = road_axis.rotated(slip)
		driver.position = center + right * driver.lane


func move(driver: Entry, time: float, distance: int):
	driver.previous = driver.row.progress
	if not driver.on_track or time < driver.launch:
		return
	driver.requested = profile[int(driver.station)] * driver.pace * sqrt(driver.stint.grip)
	if driver.row.progress >= driver.pit_start:
		plan_stop(driver, time)
	elif driver.pit_start - driver.row.progress < 275.:
		# Slow enough to reach the lane speed before the garages.
		var to_limit := driver.pit_start - driver.row.progress + LIMIT_START
		driver.requested = minf(driver.requested, sqrt(LIMIT * LIMIT + 24. * to_limit))
	var before := driver.speed
	driver.accelerate(Car.STEP, [1., 1.08, 1.14][level] * driver.pace)
	if driver.row.pit and pit_index(driver) >= LIMIT_START and pit_index(driver) < LIMIT_END:
		driver.speed = minf(driver.speed, LIMIT)
	if not driver.row.pit:
		driver.steer(Car.STEP)
	var old_axis := driver.axis
	var travel := (driver.speed + before) * .5 * Car.STEP
	driver.row.progress += travel
	driver.travel += travel
	# Project the fractional part beyond the merge on the main survey on
	# this very tick. Clamping at the lane end would cost one frame of travel.
	if driver.row.pit and driver.row.progress >= driver.pit_start + span:
		driver.row.pit = false
		driver.move = Entry.Move.YIELD
		driver.commit_until = time + 1.
		driver.stop_index += 1
		driver.lane = MERGE_LANE + driver.side_push
		driver.target = MERGE_LANE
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
