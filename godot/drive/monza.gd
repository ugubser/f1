extends "res://drive/track.gd"
## Monza 2024. All driving-specific landmarks are in the local road survey.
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

const GATES := [880, 931, 1445, 1899, 2092, 2143, 2503, 2821, 3708, 3891, 3982, 4084, 5171, 5450]
const SECTORS := [1899, 3708]
const SECTIONS := [
	{"name": "Rettifilo", "turns": "T1–2", "start": 410, "finish": 1020, "kmh": 300, "turn": 0},
	{"name": "Biassono", "turns": "T3", "start": 1020, "finish": 1540, "kmh": 145, "turn": 2},
	{"name": "Roggia", "turns": "T4–5", "start": 1590, "finish": 2230, "kmh": 285, "turn": 3},
	{"name": "Lesmo 1", "turns": "T6", "start": 2230, "finish": 2590, "kmh": 165, "turn": 5},
	{"name": "Lesmo 2", "turns": "T7", "start": 2590, "finish": 2980, "kmh": 155, "turn": 6},
	{"name": "Ascari", "turns": "T8–10", "start": 3370, "finish": 4280, "kmh": 285, "turn": 7},
	{"name": "Alboreto", "turns": "T11", "start": 4580, "finish": 5450, "kmh": 285, "turn": 10}
]
const PANELS := [
	120,
	530,
	756,
	1025,
	1212,
	1530,
	1810,
	2022,
	2240,
	2406,
	2650,
	2900,
	3150,
	3440,
	3700,
	3910,
	4120,
	4390,
	4710,
	4980,
	5255,
	5520
]


func _init(survey: Road):
	event = "Italian Grand Prix"
	approach = APPROACH
	rolling_kmh = 235.
	checkpoints = RECOVERY
	turns = TURNS
	sections = SECTIONS
	gates = GATES
	sectors = SECTORS
	recorded_slot = 4
	grid_range = Vector2i(85, 300)
	full_laps = 53
	pace_ms = 84500.
	marks = [[-1, "Your car"], [690, "Boards"], [881, "T1–2"], [3894, "Ascari"]]
	gantry = 282
	panels = PANELS
	uniform_pit = true
	pit_in = 5480
	pit_out = 661
	pit_kmh = 80
	limit_start = 141.
	limit_end = 624.
	merge_lane = 3.45
	merge_start = 850.
	service_offset = survey.box_distance
	safety_bay = 196.
	safety_offset = 4.85
	super(survey, Venues.MONZA)


func build_surface(faces: Array):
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
		widths.append(left.distance_to(right) * .5)
	surface = Surface.new(widths, limits)
	# The open right side is the mouth of the closed player pit route.
	for span in [Vector2i(5616, 5632), Vector2i(379, 403)]:
		for i in range(span.x, span.y):
			surface.right[i].x = INF


func spawn_axis(index: int) -> Vector2:
	# Point along the straight instead of the slight bend on pit entry.
	return points[index].direction_to(points[330]) if index == approach else direction(index)


func out_of_bounds(i: int, offset: float) -> bool:
	# The pit route and deep escape roads have no continuous course
	# projection. Recover before reaching their isolated scenery.
	if offset > 0. and ((i >= 5480 and i < 5632) or (i >= 379 and i < 661)):
		return offset > widths[i] + 3.
	return absf(offset) > widths[i] + 10.
