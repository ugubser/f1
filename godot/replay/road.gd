extends RefCounted
## Inverse of the venue survey fit. Defaults to Monaco 2024. World axes are east/up/south.
const OFFSET := Vector2(-276.44495836, 205.17138711)
const FIT := Vector2(0.99738807945, 0.02733033445)
const CELL := 16.0
# At a shared fork the two metre-spaced surveys can alternate as the
# nearest sample. Prefer the lap within roughly one station of uncertainty.
const PIT_TIE_SQUARED := 1.2 * 1.2
# Full service-stop hint from domain/estimated-lines.mjs. Only use its
# fraction when the Blender survey supplies the offset to the painted bay.
const SERVICE_HINT := 2.65
var line := PackedVector3Array()
var offset := OFFSET
var fit := FIT
var original_fit := FIT
var original_offset := OFFSET
var cells := {}
var main_size := 0
var garage_side := 0.
var service_bounds := Vector2i.ZERO
var box_distance := 0.
var estimate_limit := 0.
# Maximum centre displacement, left and right in metres, at each lap station.
var passing_limits := PackedFloat32Array()
# Pairs [slope, curvature] for each station on a surveyed banked road.
var banking := PackedFloat32Array()
var divider_start := 0
var divider_side := 0.
var divider := PackedFloat32Array()
var crossing := Vector2i(-1, -1)
var pit_walls: Array[PitWall] = []


class PitWall:
	var points := PackedVector2Array()
	var bounds: Rect2

	func _init(run: Array):
		for p in run:
			points.append(Vector2(p[0], p[1]))
		# Allow for the car's width as it passes the two ends of the wall.
		points[0] += points[1].direction_to(points[0]) * .9
		points[-1] += points[-2].direction_to(points[-1]) * .9
		bounds = Rect2(points[0], Vector2.ZERO)
		for p in points:
			bounds = bounds.expand(p)

	func blocks(a: Vector2, b: Vector2) -> bool:
		if not bounds.intersects(Rect2(a, b - a).abs(), true):
			return false
		for j in range(1, points.size()):
			if Geometry2D.segment_intersects_segment(a, b, points[j - 1], points[j]) != null:
				return true
		return false


class RoadSample:
	var station: int
	var neighbor: int
	var weight: float
	var held := false


func _init(tour: PackedVector3Array, pit: Array, survey := {}):
	if survey.has("fit"):
		fit = Vector2(survey.fit[0], survey.fit[1])
		offset = Vector2(survey.offset[0], survey.offset[1])
	original_fit = fit
	original_offset = offset
	main_size = tour.size()
	for run in survey.get("pit_walls", []):
		pit_walls.append(PitWall.new(run))
	if survey.has("passing_limits"):
		passing_limits = PackedFloat32Array(survey.passing_limits)
		assert(passing_limits.size() == 2 * main_size)
	if survey.has("garage_side"):
		garage_side = float(survey.garage_side)
		service_bounds = Vector2i(survey.service_bounds[0], survey.service_bounds[1])
		box_distance = float(survey.get("box_distance", 0.))
		estimate_limit = float(survey.passing_width)
	if survey.has("banking"):
		banking = PackedFloat32Array(survey.banking)
		assert(banking.size() == 2 * (main_size + pit.size()))
	if survey.has("divider"):
		divider_start = int(survey.divider[0])
		divider_side = float(survey.divider[1])
		divider = PackedFloat32Array(survey.divider.slice(2))
	for p in tour:
		line.append(p - Vector3.UP * 1.42)
	for p in pit:
		line.append(Vector3(p[0], p[1], p[2]))
	for index in line.size():
		var p := line[index]
		var cell := cell_at(p)
		if not cells.has(cell):
			cells[cell] = []
		cells[cell].append(index)


func cell_at(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / CELL), floori(p.z / CELL))


func world(xy: Vector2) -> Vector3:
	var uv := xy * Vector2(0.1, -0.1) - offset
	return Vector3(uv.dot(fit), 0, fit.cross(uv)) / fit.length_squared()


func session_point(p: Vector3) -> Dictionary:
	var xy: Vector2 = (
		(offset + Vector2(p.x, p.z).rotated(fit.angle()) * fit.length()) * Vector2(10., -10.)
	)
	return {"x": xy.x, "y": xy.y, "z": p.y * 10.}


func shift(i: int, amount: int) -> int:
	if i < main_size:
		return posmod(i + amount, main_size)
	return clampi(i + amount, main_size, line.size() - 1)


func tangent(i: int) -> Vector3:
	return (line[shift(i, 3)] - line[shift(i, -3)]).normalized()


## Keep measured coordinates intact. Only adjust optional 3D offsets for
## the usable width, including pit exits which cross the timing line.
func estimated_shift(i: int, lateral: float, measured := 0.) -> float:
	if i >= main_size:
		var j := i - main_size
		if garage_side != 0.:
			# Monaco's garages occupy the strip between the road and fast lane.
			# Blend out a parking offset before the pavement narrows again.
			var taper := smoothstep(0., 8., float(mini(j - service_bounds.x, service_bounds.y - j)))
			if box_distance > 0.:
				# Ease from the measured path. Already at or beyond the
				# service mark, keep the reported position.
				var travel := clampf(box_distance - measured * garage_side, 0., box_distance + 1.)
				return garage_side * travel * taper * minf(1., absf(lateral) / SERVICE_HINT)
			var room := maxf(0., 4.8 * taper - maxf(0., measured * garage_side))
			return garage_side * minf(absf(lateral) * taper, room)
		return lateral
	if lateral != 0. and (estimate_limit > 0. or not passing_limits.is_empty()):
		var side := signf(lateral)
		var limit := estimate_limit
		if not passing_limits.is_empty():
			limit = passing_limits[2 * i + int(side > 0.)]
		lateral = side * minf(absf(lateral), maxf(0., limit - measured * side))
	if lateral * divider_side <= 0.:
		return lateral
	var k := posmod(i - divider_start, main_size)
	if k >= divider.size():
		return lateral
	var room := maxf(0., divider[k] - measured * divider_side)
	return divider_side * minf(room, absf(lateral))


func elevation_delta(i: int, lateral: float) -> float:
	if banking.is_empty():
		return 0.
	var r := clampf(lateral, -8.2, 8.2)
	return r * (banking[2 * i] + r * banking[2 * i + 1])


func banked_tangent(i: int, lateral: float) -> Vector3:
	var a := shift(i, -3)
	var b := shift(i, 3)
	var v := line[b] - line[a]
	v.y += elevation_delta(b, lateral) - elevation_delta(a, lateral)
	return v.normalized()


## A station sample for the camera tour and the independent wheel audit.
func at_station(i: int, lateral := 0.) -> Transform3D:
	var forward := tangent(i)
	var right := forward.cross(Vector3.UP).normalized()
	return chassis(i, i, 0., line[i], forward, right, estimated_shift(i, lateral))


func chassis(
	i: int, j: int, t: float, p: Vector3, forward: Vector3, right: Vector3, lateral: float
) -> Transform3D:
	# Apply only the optional *horizontal* displacement. Rolling first
	# would shorten a pass, and could move a recorded car towards the wall.
	p += right * lateral
	p.y = lerpf(line[i].y, line[j].y, t) + .032
	if banking.is_empty():
		return Transform3D(Basis(forward, right.cross(forward), right), p)
	var across := (p - line[i].lerp(line[j], t)).dot(right)
	p.y += lerpf(elevation_delta(i, across), elevation_delta(j, across), t)
	# Both the gradient along the road and the local roll change between
	# the high and low lines of a progressive bank.
	var slope := lerpf(banking[2 * i], banking[2 * j], t)
	var curve := lerpf(banking[2 * i + 1], banking[2 * j + 1], t)
	right.y = slope + 2. * curve * clampf(across, -8.2, 8.2)
	forward = banked_tangent(i, across).lerp(banked_tangent(j, across), t).normalized()
	var normal := right.cross(forward).normalized()
	return Transform3D(Basis(forward, normal, forward.cross(normal)), p)


func nearest(pos: Vector3, course: Vector2) -> int:
	var cell := cell_at(pos)
	var deck := -1
	if crossing.x >= 0 and course.length_squared() >= 25.:
		var delta := pos - line[crossing.x]
		if delta.x * delta.x + delta.z * delta.z < 20. * 20.:
			# The session fit may rotate between seasons. Compare in the
			# survey frame, without moving the car or trusting source Z.
			var travel := Vector2(course.x, -course.y).rotated(-fit.angle()).normalized()
			var lower := tangent(crossing.x)
			var upper := tangent(crossing.y)
			var low := travel.dot(Vector2(lower.x, lower.z))
			var high := travel.dot(Vector2(upper.x, upper.z))
			# Yas Marina's decks meet at 56 degrees. Even a perfect
			# approach only scores a .43 lead over the other deck.
			var margin := minf(.45, .35 * (1. - lower.dot(upper)))
			if maxf(low, high) > .8 and absf(low - high) > margin:
				deck = crossing.x if low > high else crossing.y
	var best := INF
	var index := -1
	for x in range(-1, 2):
		for z in range(-1, 2):
			for i in cells.get(cell + Vector2i(x, z), []):
				if deck >= 0 and absi(i - deck) > 35:
					continue
				var d := line[i] - pos
				var distance := d.x * d.x + d.z * d.z
				if i >= main_size:
					distance += PIT_TIE_SQUARED
				if distance < best:
					best = distance
					index = i
	return index


func discontinuity(sample: Dictionary) -> bool:
	if sample.segment_ms <= 0.:
		return false
	var distance: float = sample.course.length()
	# Same threshold as pitLaneFromStops in domain/replay.mjs, in feed units.
	# Some sessions alternate between a real fix and a remote placeholder.
	if distance > maxf(250., 1.667 * sample.segment_ms):
		return true
	if distance < 30. or pit_walls.is_empty():
		return false
	var a := world(sample.recorded_xy)
	var b := world(sample.recorded_xy + sample.course)
	for wall in pit_walls:
		if wall.blocks(Vector2(a.x, a.z), Vector2(b.x, b.z)):
			# A bend on a single road can look like a crossing in plan.
			var i := nearest(a, sample.course)
			var j := nearest(b, sample.course)
			return i >= 0 and j >= 0 and (i < main_size) != (j < main_size)
	return false


func sample_pose(sample: Dictionary, projection: RoadSample) -> Transform3D:
	# Hold only the 3D model until the next actual fix. No earlier entry,
	# invented path or change to the map. Seeking gives the same result.
	projection.held = discontinuity(sample)
	if projection.held:
		return pose(sample.recorded_xy, sample.recorded_lateral, projection)
	return pose(sample.xy, sample.lateral, projection, sample.course)


func pose(
	xy: Vector2, lateral: float, projection: RoadSample = null, course := Vector2.ZERO
) -> Transform3D:
	var pos := world(xy)
	var index := nearest(pos, course)
	if index < 0:
		return Transform3D.IDENTITY
	# Interpolate road height and orientation only. Keep both recorded horizontal axes.
	var axis := tangent(index)
	var fraction := (pos - line[index]).dot(Vector3(axis.x, 0, axis.z))
	var neighbor := shift(index, 1 if fraction >= 0 else -1)
	var spacing := line[index].distance_to(line[neighbor])
	var f := minf(1, absf(fraction) / maxf(0.001, spacing))
	if projection:
		projection.station = index
		projection.neighbor = neighbor
		projection.weight = f
	var forward := axis.lerp(tangent(neighbor), f).normalized()
	var right := forward.cross(Vector3.UP).normalized()
	if lateral != 0. and (garage_side != 0. or lateral * divider_side > 0. or not passing_limits.is_empty()):
		var measured := (pos - line[index]).dot(right)
		lateral = lerpf(
			estimated_shift(index, lateral, measured),
			estimated_shift(neighbor, lateral, measured),
			f
		)
	return chassis(index, neighbor, f, pos, forward, right, lateral)
