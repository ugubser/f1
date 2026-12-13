extends RefCounted
## Inverse of the venue survey fit. Defaults to Monaco 2024. World axes are east/up/south.
const OFFSET := Vector2(-276.44495836, 205.17138711)
const FIT := Vector2(0.99738807945, 0.02733033445)
const CELL := 16.0
var line := PackedVector3Array()
var offset := OFFSET
var fit := FIT
var original_fit := FIT
var original_offset := OFFSET
var cells := {}
var main_size := 0
var divider_start := 0
var divider_side := 0.
var divider := PackedFloat32Array()
var crossing := Vector2i(-1, -1)


class RoadSample:
	var station: int
	var neighbor: int
	var weight: float


func _init(tour: PackedVector3Array, pit: Array, survey := {}):
	if survey.has("fit"):
		fit = Vector2(survey.fit[0], survey.fit[1])
		offset = Vector2(survey.offset[0], survey.offset[1])
	original_fit = fit
	original_offset = offset
	main_size = tour.size()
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


## Only the optional passing estimate may move towards a tight pit wall.
## Keep the original fix even if it already lies beyond the usable width.
func estimated_shift(i: int, lateral: float, measured := 0.) -> float:
	var j := i - divider_start
	if lateral * divider_side <= 0. or j < 0 or j >= divider.size():
		return lateral
	var room := maxf(0., divider[j] - measured * divider_side)
	return divider_side * minf(room, absf(lateral))


func pose(
	xy: Vector2, lateral: float, projection: RoadSample = null, course := Vector2.ZERO
) -> Transform3D:
	var pos := world(xy)
	var cell := cell_at(pos)
	var deck := -1
	if crossing.x >= 0 and course.length_squared() >= 25.:
		var delta := pos - line[crossing.x]
		if delta.x * delta.x + delta.z * delta.z < 20. * 20.:
			# The session fit may rotate between seasons. Compare in the
			# survey frame, without moving the car or trusting source Z.
			var travel := (world(xy + course) - pos).normalized()
			var low := travel.dot(tangent(crossing.x))
			var high := travel.dot(tangent(crossing.y))
			if maxf(low, high) > .8 and absf(low - high) > .45:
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
				if distance < best:
					best = distance
					index = i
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
	pos.y = lerpf(line[index].y, line[neighbor].y, f) + 0.032
	var forward := axis.lerp(tangent(neighbor), f).normalized()
	var right := forward.cross(Vector3.UP).normalized()
	if not divider.is_empty() and lateral * divider_side > 0.:
		var measured := (pos - line[index]).dot(right)
		lateral = lerpf(
			estimated_shift(index, lateral, measured),
			estimated_shift(neighbor, lateral, measured),
			f
		)
	return Transform3D(Basis(forward, right.cross(forward), right), pos + right * lateral)
