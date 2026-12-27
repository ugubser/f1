extends "res://drive/track.gd"
## Marina Bay 2024. Distances are local survey stations. The measured line
## is seldom in the centre of the road, especially on the two pit approaches.
const TURNS := [
	[320, -1, "01   Sheares", 85],
	[384, 1, "02   Pit exit", 110],
	[459, -1, "03   Republic", 70],
	[602, -1, "04   Republic Blvd", 180],
	[867, 1, "05   Raffles", 90],
	[1300, 1, "06   Raffles Blvd", 240],
	[1670, -1, "07   Nicoll Highway", 85],
	[1891, 1, "08   Stamford", 55],
	[2082, -1, "09   Connaught", 85],
	[2505, -1, "10   Cricket Club", 90],
	[2652, 1, "11   Empress Place", 75],
	[2739, -1, "12   Anderson Bridge", 90],
	[2920, -1, "13   Fullerton", 50],
	[3455, 1, "14   Esplanade", 65],
	[3700, -1, "15   Raffles Ave", 185],
	[4187, 1, "16   Bayfront", 65],
	[4264, -1, "17   Sheares Bridge", 100],
	[4530, -1, "18   Flyer", 100],
	[4630, -1, "19   Promenade", 155]
]
const SECTIONS := [
	{"name": "Sheares", "turns": "T1–3", "start": 55, "finish": 554, "kmh": 245, "turn": 0},
	{"name": "Republic", "turns": "T4–6", "start": 554, "finish": 1400, "kmh": 115, "turn": 3},
	{"name": "Stamford", "turns": "T7–9", "start": 1400, "finish": 2205, "kmh": 290, "turn": 6},
	{
		"name": "Anderson Bridge",
		"turns": "T10–12",
		"start": 2240,
		"finish": 2830,
		"kmh": 205,
		"turn": 9
	},
	{"name": "Fullerton", "turns": "T13–14", "start": 2830, "finish": 3600, "kmh": 155, "turn": 12},
	{"name": "Bayfront", "turns": "T15–17", "start": 3600, "finish": 4360, "kmh": 165, "turn": 14},
	{"name": "Flyer", "turns": "T18–19", "start": 4360, "finish": 4790, "kmh": 170, "turn": 17}
]


func _init(survey: Road):
	event = "Singapore Grand Prix"
	approach = 4720
	rolling_kmh = 185.
	checkpoints = [
		45,
		245,
		414,
		540,
		735,
		982,
		1370,
		1790,
		1995,
		2205,
		2410,
		2610,
		2830,
		3035,
		3310,
		3570,
		3860,
		4110,
		4360,
		4690,
		4750,
		4810
	]
	turns = TURNS
	sections = SECTIONS
	# Median projection of clean sector crossings in session 9606.
	sectors = [1570, 3355]
	# All gates precede the fork. The guided route takes the last two
	# turns in the lane and passes the same stripe as the main straight.
	gates = [
		348,
		398,
		493,
		629,
		884,
		1317,
		1570,
		1705,
		1909,
		2101,
		2526,
		2668,
		2756,
		2940,
		3355,
		3478,
		3727,
		4209,
		4295,
		4490
	]
	recorded_slot = 9
	grid_range = Vector2i(4750, 75)
	full_laps = 62
	pace_ms = 99000.
	marks = [[-1, "Your car"], [2795, "Bridge"], [2940, "Hairpin"], [4470, "Flyer"]]
	passing_zones = [
		Vector2i(0, 180),
		Vector2i(545, 735),
		Vector2i(980, 1515),
		Vector2i(2165, 2380),
		Vector2i(3030, 3340),
		Vector2i(3620, 4020),
		Vector2i(4710, 4863)
	]
	queue_zone = Vector2i(2590, 3005)
	gantry = 69
	gantry_height = 5.966
	panels = [
		124,
		268,
		367,
		519,
		698,
		825,
		1001,
		1220,
		1435,
		1590,
		1750,
		1861,
		2015,
		2140,
		2270,
		2420,
		2570,
		2645,
		2742,
		2893,
		3021,
		3240,
		3420,
		3580,
		3795,
		4006,
		4152,
		4323,
		4490,
		4634,
		4788
	]
	# blender/studies/singapore_survey.py and marina_pits.py. Both the
	# branch and the service apron are left of the racing direction.
	pit_side = -1.
	pit_in = 4522
	pit_out = 446
	pit_kmh = 60
	shared_entry_end = 61.
	entry_clearance = 2.
	limit_start = 169.
	limit_end = 557.
	merge_lane = -2.55
	merge_start = 712.
	service_offset = -survey.box_distance
	safety_bay = 207.
	safety_offset = -5.67
	super(survey, Venues.SINGAPORE)


func build_surface(faces: Array):
	var data: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(directory + "drive.json")
	)
	assert(length == 4864 and data.walls_mm.size() == length)
	var edges := PackedVector2Array()
	for i in length:
		# The first two vertices of each road quad span the asphalt.
		# Use the smaller half only for conservative broad-phase tests.
		var a: Array = faces[2 * i][0]
		var b: Array = faces[2 * i][1]
		var pair := Vector2(
			points[i].distance_to(Vector2(a[0], a[2])), points[i].distance_to(Vector2(b[0], b[2]))
		)
		edges.append(pair)
		widths.append(minf(pair.x, pair.y))
	surface = Surface.new(widths)
	surface.street = true
	surface.edges = edges
	for i in length:
		var wall: Array = data.walls_mm[i]
		surface.left.append(Vector4(wall[0] * .001, 16., 0., 0.))
		surface.right.append(Vector4(wall[1] * .001, 16., 0., 0.))
	surface.add_kerbs(data.kerbs)
	surface.build_nearest()
