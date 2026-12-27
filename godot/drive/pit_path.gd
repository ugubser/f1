extends RefCounted
## Three distinct coordinates along a pit visit. The artist's samples need
## not be equidistant. The limiter uses metres, the tower uses race distance,
## and the chassis follows the actual pit survey, including the blend lanes.
const Road = preload("res://replay/road.gd")
var points := PackedVector2Array()
var tangents := PackedVector2Array()
var metres := PackedFloat64Array()
var span: float
var to_line: float
var stripe: float
var length: float
var last: int
var uniform: bool


func _init(road: Road, entry: int, exit: int, uniform_stations: bool):
	to_line = road.main_size - entry
	span = to_line + exit
	uniform = uniform_stations
	for i in range(road.main_size, road.line.size()):
		var p := road.line[i]
		points.append(Vector2(p.x, p.z))
		if i > road.main_size:
			length += road.line[i - 1].distance_to(p)
		metres.append(length)
	last = points.size() - 1
	for i in points.size():
		tangents.append(points[maxi(0, i - 3)].direction_to(points[mini(last, i + 3)]))
	assert(road.line[road.main_size].distance_to(road.line[entry]) < .1)
	assert(road.line[-1].distance_to(road.line[exit]) < .1)
	if uniform:
		# Monza's original race odometer uses one unit per main-road
		# station. Keep that convention for saved strategies and timings.
		length = span
		stripe = to_line
		return
	# Intersect a plane through the chequered stripe. A nearest-road
	# search can jump to the other side of the harbour or across a hairpin.
	var normal := road.tangent(0)
	var previous := normal.dot(road.line[road.main_size] - road.line[0])
	for i in range(1, points.size()):
		var side := normal.dot(road.line[road.main_size + i] - road.line[0])
		if previous < 0. and side >= 0.:
			stripe = lerpf(metres[i - 1], metres[i], -previous / (side - previous))
			break
		previous = side
	assert(stripe > 0. and stripe < length)


# Use a continuous frame. A step in heading also kicks an offset
# chassis sideways as it drives across a sample boundary.
func axis_at(index: float) -> Vector2:
	var k := clampi(int(index), 0, last - 1)
	return tangents[k].lerp(tangents[k + 1], index - k).normalized()


func distance_at(index: float) -> float:
	if uniform:
		return index * length / last
	var k := clampi(int(index), 0, last - 1)
	return lerpf(metres[k], metres[k + 1], index - k)


func index_at(distance: float) -> float:
	if uniform:
		return distance * last / length
	var k := clampi(metres.bsearch(distance), 1, last)
	return k - 1 + inverse_lerp(metres[k - 1], metres[k], distance)


func progress(distance: float) -> float:
	if uniform:
		return distance
	if distance < stripe:
		return distance * to_line / stripe
	return to_line + (distance - stripe) * (span - to_line) / (length - stripe)


func distance_for(progress_from_entry: float) -> float:
	if uniform:
		return progress_from_entry
	if progress_from_entry < to_line:
		return progress_from_entry * stripe / to_line
	return stripe + (progress_from_entry - to_line) * (length - stripe) / (span - to_line)


func advance(progress_from_entry: float, travel: float) -> float:
	if uniform:
		return progress_from_entry + travel
	var distance := distance_for(progress_from_entry) + travel
	return span + (distance - length) if distance >= length else progress(distance)
