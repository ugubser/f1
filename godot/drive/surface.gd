extends RefCounted
## Cross sections of the Blender road. Values are metres relative to the
## surveyed centreline. The two sides often have very different runoffs.
enum Kind { ROAD, KERB, APRON, GRASS, GRAVEL }
const GRIP := [1., .86, .81, .44, .36]
const RESISTANCE := [0., .48, .64, 4., 9.]
const NAMES := ["", "KERB", "RUNOFF", "GRASS", "GRAVEL"]
const WHEELS := [
	Vector2(1.74, -.832), Vector2(1.74, .832), Vector2(-1.83, -.791), Vector2(-1.83, .791)
]

var left := PackedVector4Array()
var right := PackedVector4Array()
var kerbs := PackedVector2Array()
var widths: PackedFloat32Array
var length: int
var nearest := PackedVector2Array()


func _init(edges: PackedFloat32Array, data: Dictionary):
	widths = edges
	length = widths.size()
	assert(data.stations == length and data.left.size() == length and data.right.size() == length)
	for edge in data.left:
		left.append(Vector4(edge[0], edge[1], edge[2], edge[3]) * .1)
	for edge in data.right:
		right.append(Vector4(edge[0], edge[1], edge[2], edge[3]) * .1)
	kerbs.resize(length)
	for strip in data.kerbs:
		for i in range(strip[0], strip[1]):
			# Match the tapered ends of trackside.Road.kerbs.
			var taper := minf(1., minf(i - strip[0] + 1., strip[1] - i + 1.) * .23)
			var pair := kerbs[i]
			pair[int(strip[2] > 0)] = strip[3] * taper
			kerbs[i] = pair
	# Broad phase for the chassis, including both overhangs.
	for i in length:
		var pair := Vector2(INF, INF)
		for j in range(i - 4, i + 5):
			var k := posmod(j, length)
			pair = pair.min(Vector2(left[k].x, right[k].x))
		nearest.append(pair)


func kind(i: int, lateral: float) -> int:
	var distance := absf(lateral)
	var beyond := distance - widths[i]
	if beyond <= 0.:
		return Kind.ROAD
	if beyond <= kerbs[i][int(lateral > 0.)]:
		return Kind.KERB
	var band := right[i] if lateral > 0. else left[i]
	if distance >= band.z and distance < band.w:
		return Kind.GRAVEL
	return Kind.APRON if beyond <= band.y else Kind.GRASS


func rise(i: int, lateral: float) -> float:
	var beyond := absf(lateral) - widths[i]
	if beyond <= 0.:
		return 0.
	var span := kerbs[i][int(lateral > 0.)]
	if beyond <= span:
		return lerpf(.017, .062, beyond / span)
	var wall := right[i].x if lateral > 0. else left[i].x
	return -.009 - .068 * clampf(beyond / maxf(.1, wall - widths[i]), 0., 1.)


func barrier(i: int, positive: bool) -> float:
	# The open right side is the mouth of the closed player pit route.
	if positive and ((i >= 5616 and i < 5632) or (i >= 379 and i < 403)):
		return INF
	return right[i].x if positive else left[i].x
