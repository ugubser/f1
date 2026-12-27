extends RefCounted
## The safety car occupies a real place on the local road but never a grid
## slot, timing row or pit box. Use a separate wheel and route odometer.
const Course = preload("res://drive/racing/course.gd")
const Entry = preload("res://drive/racing/entry.gd")
const Car = preload("res://drive/car.gd")
const IN_LAP := 980.
# The surveyed pit lane shares the first few metres with the straight.
# Leave the fast lane on the apron before the first white garages.
const FORK_CLEAR := 64.
var bay: float
var pull_off: float
var course: Course
var visible := false
var in_lane := false
var parked := false
var limit := INF
var speed := 0.
var station := 0.
var travel := 0.
var to_pits := 0.
var lane_metres := 0.
var braking := false
var flash: bool:
	get:
		return visible and not in_lane and to_pits > IN_LAP


func _init(route: Course):
	course = route
	var track := course.track
	bay = track.pit_path.distance_at(track.safety_bay)
	pull_off = track.pit_path.distance_at(track.safety_bay - (16. if track.surface.street else 43.))


func deploy(leader: Entry, field: Array[Entry]):
	# Model pickup ahead of the field. Leave braking room to the nearest
	# car, including a backmarker between the race leader and the pickup.
	visible = true
	in_lane = false
	parked = false
	limit = INF
	braking = false
	travel = 0.
	lane_metres = 0.
	var lead := leader.station
	var offset := maxf(30., leader.speed * 1.3)
	speed = minf(leader.speed, 45.)
	for attempt in field.size() + 1:
		station = fposmod(lead + offset, course.length)
		var clear := true
		for driver in field:
			if not driver.on_track or driver.row.pit:
				continue
			var rear := wrapf(station - driver.station, -course.length * .5, course.length * .5)
			var brake := maxf(0., (driver.speed * driver.speed - speed * speed) / 22.)
			var needed := 26. + brake + driver.speed * .3
			if rear > -25. and rear < needed:
				offset += needed - rear + 1.
				clear = false
				break
		if clear:
			break
	to_pits = fposmod(course.track.pit_in - station, course.length)
	if to_pits < 1900.:
		to_pits += course.length


func offset_at(j: float) -> float:
	return course.track.safety_offset * smoothstep(pull_off, bay - 4., j)


func separation(driver: Entry) -> float:
	# Positive when the safety car is ahead on the same route. Compare
	# metres along the pit survey once the two cars have left the track.
	if not in_lane:
		if driver.row.pit:
			return -to_pits - course.pit_metres(driver)
		return wrapf(station - driver.station, -course.length * .5, course.length * .5)
	if absf(offset_at(lane_metres)) > 3.5:
		return INF
	if driver.row.pit:
		return lane_metres - course.pit_metres(driver)
	if lane_metres >= FORK_CLEAR and driver.pit_start - driver.row.progress > 220.:
		return INF
	return course.track.pit_in + lane_metres - driver.station


func advance(pace: PackedFloat32Array):
	if not visible or parked:
		return
	var goal := minf(36., pace[int(station)] * .71)
	if in_lane:
		var approach := maxf(0., course.limit_start - 1. - lane_metres)
		goal = minf(36., sqrt(course.limit * course.limit + 14. * approach))
		goal = minf(goal, sqrt(11. * (bay - lane_metres)))
	var before := speed
	goal = minf(goal, limit)
	speed = move_toward(speed, goal, (9. if goal < speed else 6.) * Car.STEP)
	if in_lane:
		speed = course.regulated(lane_metres, before, speed)
	braking = before > speed + .01
	var ds := (before + speed) * .5 * Car.STEP
	travel += ds
	to_pits -= ds
	if to_pits <= 0.:
		lane_metres = -to_pits
		in_lane = true
		if lane_metres >= bay:
			lane_metres = bay
			braking = false
			parked = true
			speed = 0.
	else:
		station = fposmod(station + ds, course.length)


func pose() -> Transform3D:
	var road := course.track.road
	if in_lane:
		var index := course.track.pit_path.index_at(lane_metres)
		var j := int(index)
		var k := course.length + j
		var origin := road.line[k].lerp(road.line[k + 1], index - j)
		var axis := road.line[maxi(course.length, k - 2)].direction_to(road.line[k + 2])
		var side := axis.cross(Vector3.UP).normalized()
		origin += side * offset_at(lane_metres)
		var slope := (offset_at(lane_metres + 1.) - offset_at(lane_metres - 1.)) * .5
		axis = (axis + side * slope).normalized()
		side = axis.cross(Vector3.UP).normalized()
		return Transform3D(Basis(axis, side.cross(axis), side), origin + Vector3.UP * .032)
	var index := int(station)
	var next := course.tangent[(index + 1) % course.length]
	var forward := course.tangent[index].lerp(next, station - index).normalized()
	var center := course.track.point(station)
	var offset := minf(2.9, course.track.lanes[index].y) * (1. - smoothstep(0., 80., travel))
	center += Vector2(-forward.y, forward.x) * offset
	return course.track.pose(center, forward, station)
