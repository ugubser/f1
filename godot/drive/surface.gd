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
var street := false
# Independent distances to the two painted edges on asymmetric decks.
var edges := PackedVector2Array()
var nearest := PackedVector2Array()


func _init(half_widths: PackedFloat32Array, data: Dictionary = {}):
	widths = half_widths
	length = widths.size()
	kerbs.resize(length)
	if not data:
		return
	assert(data.stations == length and data.left.size() == length and data.right.size() == length)
	for edge in data.left:
		left.append(Vector4(edge[0], edge[1], edge[2], edge[3]) * .1)
	for edge in data.right:
		right.append(Vector4(edge[0], edge[1], edge[2], edge[3]) * .1)
	add_kerbs(data.kerbs)
	build_nearest()


func add_kerbs(strips: Array):
	for strip in strips:
		for i in range(strip[0], strip[1]):
			# Match the tapered ends of trackside.Road.kerbs.
			var taper := minf(1., minf(i - strip[0] + 1., strip[1] - i + 1.) * .23)
			var pair := kerbs[i]
			pair[int(strip[2] > 0)] = strip[3] * taper
			kerbs[i] = pair


func build_nearest():
	# Broad phase for the chassis, including both overhangs.
	for i in length:
		var pair := Vector2(INF, INF)
		for j in range(i - 4, i + 5):
			var k := posmod(j, length)
			pair = pair.min(Vector2(left[k].x, right[k].x))
		nearest.append(pair)


func edge(i: int, lateral: float) -> float:
	return widths[i] if edges.is_empty() else edges[i][int(lateral > 0.)]


func kind(i: int, lateral: float) -> int:
	var distance := absf(lateral)
	if street and edges.is_empty():
		var start := kerbs[i][int(lateral > 0.)]
		if start and distance >= start:
			return Kind.KERB
	var beyond := distance - edge(i, lateral)
	if beyond <= 0.:
		return Kind.ROAD
	if beyond <= kerbs[i][int(lateral > 0.)]:
		return Kind.KERB
	var band := right[i] if lateral > 0. else left[i]
	if distance >= band.z and distance < band.w:
		return Kind.GRAVEL
	return Kind.APRON if beyond <= band.y else Kind.GRASS


func kerb_height(i: int, lateral: float) -> float:
	var start := kerbs[i][int(lateral > 0.)]
	var d := minf(5.22, absf(lateral))
	if not start or d < start:
		return 0.
	if start < 3.9:
		if d < 3.91:
			return remap(d, 3.82, 3.91, .028, .053)
		return remap(d, 3.91, 4.43, .053, .083) if d < 4.43 else remap(d, 4.43, 5.145, .083, .151)
	if d < 4.22:
		return remap(d, 3.99, 4.22, .019, .057)
	return remap(d, 4.22, 4.71, .057, .095) if d < 4.71 else remap(d, 4.71, 5.31, .095, .137)


func rise(i: int, lateral: float) -> float:
	if street and edges.is_empty():
		return kerb_height(i, lateral)
	var width := edge(i, lateral)
	var beyond := absf(lateral) - width
	if beyond <= 0.:
		return 0.
	var span := kerbs[i][int(lateral > 0.)]
	if beyond <= span:
		return lerpf(.017, .062, beyond / span)
	var wall := right[i].x if lateral > 0. else left[i].x
	return -.009 - .068 * clampf(beyond / maxf(.1, wall - width), 0., 1.)


func barrier(i: int, positive: bool) -> float:
	return right[i].x if positive else left[i].x
