extends RefCounted
## Metres in the XZ plane. The survey supplies contact and timing geometry.
## It never sets the driver's heading, speed or lateral position.
const Road = preload("res://replay/road.gd")
const Vehicle = preload("res://replay/vehicle.gd")
const Surface = preload("res://drive/surface.gd")
const DIRECTORY := "res://art/monza/"
const APPROACH := 5625
# Recovery points on clear stretches before each corner complex.
const RECOVERY := [370, 1080, 1700, 2250, 2630, 3360, 4390, 5450]
# Entry station, direction, name and a conservative practice speed in km/h.
const TURNS := [
	[866, 1, "01   Rettifilo", 62],
	[912, -1, "02   Rettifilo", 54],
	[1204, 1, "03   Biassono", 235],
	[2060, -1, "04   Roggia", 70],
	[2123, 1, "05   Roggia", 95],
	[2460, 1, "06   Lesmo 1", 115],
	[2790, 1, "07   Lesmo 2", 105],
	[3860, -1, "08   Ascari", 98],
	[3950, 1, "09   Ascari", 145],
	[4050, -1, "10   Ascari", 100],
	[5100, 1, "11   Alboreto", 112]
]

var road: Road
var vehicle: Vehicle
var points := PackedVector2Array()
var widths := PackedFloat32Array()
var surface: Surface
var length: int


func _init(survey: Road):
	road = survey
	length = road.main_size
	var faces: Array = JSON.parse_string(FileAccess.get_file_as_string(DIRECTORY + "road.json"))
	var limits: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(DIRECTORY + "drive.json")
	)
	# In this unbanked bake the first two triangles per station span the
	# primary road. The pit and merge triangles follow the complete lap.
	for i in length:
		var center := flat(road.line[i])
		var a: Array = faces[2 * i][0]
		var b: Array = faces[2 * i][1]
		var left := Vector2(a[0], a[2])
		var right := Vector2(b[0], b[2])
		assert(center.distance_to((left + right) * .5) < .01)
		points.append(center)
		widths.append(left.distance_to(right) * .5)
	surface = Surface.new(widths, limits)
	vehicle = Vehicle.new(road, "", faces)


static func flat(p: Vector3) -> Vector2:
	return Vector2(p.x, p.z)


func direction(i: int) -> Vector2:
	return points[posmod(i - 3, length)].direction_to(points[(i + 3) % length])


func point(s: float) -> Vector2:
	var index := floori(s)
	return points[posmod(index, length)].lerp(points[posmod(index + 1, length)], s - index)


## Only search consecutive main-road segments. The parallel pit lane and
## the opposite side of a chicane must never become a shortcut.
func project(pos: Vector2, previous: float) -> float:
	var best := INF
	var result := previous
	var from := floori(previous)
	for j in range(from - 4, from + 5):
		var i := posmod(j, length)
		var a := points[i]
		var v := points[(i + 1) % length] - a
		var weight := clampf((pos - a).dot(v) / v.length_squared(), 0., 1.)
		var d := pos.distance_squared_to(a + v * weight)
		if d < best:
			best = d
			result = j + weight
	return fposmod(result, float(length))


func limit(i: int, offset: float, axis: Vector2) -> float:
	var wall := surface.nearest[i]
	var forward := direction(i)
	var extent := absf(forward.dot(axis)) * 1.04 + absf(forward.cross(axis)) * 3.05
	return (wall.y if offset > 0. else wall.x) - extent - .24


## Test the leading and trailing outside corners against the local wall.
## XY is the outward normal, Z is the depth that needs resolving.
func contact(pos: Vector2, axis: Vector2, station: float, offset: float) -> Vector3:
	if absf(offset) < limit(int(station), offset, axis):
		return Vector3.ZERO
	var side := signf(offset)
	var edge := Vector2(-axis.y, axis.x)
	if axis.dot(direction(int(station))) < 0.:
		edge = -edge
	var hit := Vector3.ZERO
	for span in [-2.86, 2.96]:
		var tip: Vector2 = pos + axis * span + edge * side * 1.02
		var s := project(tip, station)
		var i := int(s)
		var a := surface.barrier(i, side > 0.)
		var b := surface.barrier((i + 1) % length, side > 0.)
		if not is_finite(a + b):
			continue
		var fwd := direction(i)
		var delta := side * fwd.cross(tip - point(s)) + .05 - lerpf(a, b, s - i)
		if delta > hit.z:
			var normal := (Vector2(-fwd.y, fwd.x) * side - fwd * (b - a)).normalized()
			hit = Vector3(normal.x, normal.y, delta)
	return hit


func out_of_bounds(i: int, offset: float) -> bool:
	# The pit route and deep escape roads have no continuous course
	# projection. Recover before reaching their isolated scenery.
	if offset > 0. and ((i >= 5480 and i < 5632) or (i >= 379 and i < 661)):
		return offset > widths[i] + 3.
	return absf(offset) > widths[i] + 10.


func recovery(station: float) -> int:
	var result := APPROACH
	for checkpoint in RECOVERY:
		if station < checkpoint:
			break
		result = checkpoint
	return result


func next_turn(station: float) -> Array:
	for turn in TURNS:
		if station < turn[0] + 8:
			return turn
	return TURNS[0]


## Fit the chassis plane under the four wheel centres. Off the edge of the
## asphalt a missing wheel uses the local road grade up to the recovery limit.
func pose(pos: Vector2, axis: Vector2, station: float) -> Transform3D:
	var i := floori(station)
	var at := road.line[i].lerp(road.line[(i + 1) % length], station - i)
	var tangent := road.tangent(i)
	var right := Vector2(-axis.y, axis.x)
	var slopes := flat(tangent) * tangent.y / maxf(.5, flat(tangent).length_squared())
	var y := at.y + slopes.dot(pos - flat(at))
	var fl := wheel_height(pos, axis * 1.74 - right * .832, y, slopes, station)
	var fr := wheel_height(pos, axis * 1.74 + right * .832, y, slopes, station)
	var rl := wheel_height(pos, axis * -1.83 - right * .791, y, slopes, station)
	var rr := wheel_height(pos, axis * -1.83 + right * .791, y, slopes, station)
	var grade := ((fl + fr) - (rl + rr)) * .5 / 3.57
	var roll := ((fr - fl) / 1.664 + (rr - rl) / 1.582) * .5
	var x := Vector3(axis.x, grade, axis.y).normalized()
	var z := Vector3(right.x, roll, right.y)
	var up := z.cross(x).normalized()
	var floor_y := (fl + fr + rl + rr) * .25 + grade * .045
	return Transform3D(Basis(x, up, x.cross(up)), Vector3(pos.x, floor_y + .032, pos.y))


func wheel_height(
	pos: Vector2, offset: Vector2, height: float, slopes: Vector2, station: float
) -> float:
	var p := pos + offset
	var y := height + offset.dot(slopes)
	var gap := vehicle.surface_distance(Vector3(p.x, y + .5, p.y), Vector3.DOWN)
	if absf(gap - .5) < .25:
		y += .5 - gap
	var s := project(p, station)
	return y + surface.rise(int(s), direction(int(s)).cross(p - point(s)))
