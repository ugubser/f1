extends "res://drive/track.gd"
## Monaco 2024. The timing stripe lies between the front row and Sainte
## Dévote. The service apron is left of the fast lane, behind the divider.
const TURNS := [
	[166, 1, "01   Sainte Dévote", 60],
	[412, 1, "02   Beau Rivage", 145],
	[683, -1, "03   Massenet", 90],
	[846, 1, "04   Casino", 75],
	[1068, 1, "05   Mirabeau", 50],
	[1193, -1, "06   Fairmont", 35],
	[1265, 1, "07   Mirabeau Bas", 55],
	[1353, 1, "08   Portier", 50],
	[1686, 1, "09   Tunnel", 150],
	[2018, -1, "10   Nouvelle", 50],
	[2049, 1, "11   Nouvelle", 55],
	[2286, -1, "12   Tabac", 75],
	[2450, -1, "13   Louis Chiron", 65],
	[2487, 1, "14   Louis Chiron", 85],
	[2621, 1, "15   Piscine", 50],
	[2646, -1, "16   Piscine", 50],
	[2723, -1, "17   Rascasse", 115],
	[2819, 1, "18   La Rascasse", 55],
	[2921, 1, "19   Antony Noghès", 55]
]
const SECTIONS := [
	{"name": "Sainte Dévote", "turns": "T1", "start": 12, "finish": 320, "kmh": 215, "turn": 0},
	{"name": "Casino", "turns": "T2–4", "start": 324, "finish": 953, "kmh": 160, "turn": 1},
	{"name": "Fairmont", "turns": "T5–6", "start": 955, "finish": 1250, "kmh": 145, "turn": 4},
	{"name": "Portier", "turns": "T7–8", "start": 1250, "finish": 1465, "kmh": 60, "turn": 6},
	{
		"name": "Tunnel & chicane",
		"turns": "T9–11",
		"start": 1465,
		"finish": 2180,
		"kmh": 145,
		"turn": 8
	},
	{
		"name": "Swimming Pool",
		"turns": "T12–16",
		"start": 2180,
		"finish": 2710,
		"kmh": 145,
		"turn": 11
	},
	{"name": "La Rascasse", "turns": "T17–19", "start": 2710, "finish": 3040, "kmh": 95, "turn": 16}
]
# Inside blocks from blender/monaco/build.py and riviera.py. Fairmont uses
# the separately surveyed profile in monaco/study/surfaces.py.
const KERBS := [
	[139, 193, 1],
	[672, 821, -1],
	[835, 900, 1],
	[1060, 1112, 1],
	[1184, 1238, -1],
	[1258, 1304, 1],
	[1345, 1400, 1],
	[2027, 2055, -1],
	[2055, 2100, 1],
	[2310, 2370, -1],
	[2448, 2498, -1],
	[2498, 2530, 1],
	[2643, 2668, 1],
	[2671, 2724, -1],
	[2819, 2876, 1],
	[2925, 2963, 1]
]


func _init(survey: Road):
	event = "Monaco Grand Prix"
	approach = 3065
	rolling_kmh = 145.
	checkpoints = [
		45, 345, 608, 812, 975, 1136, 1249, 1320, 1510, 1840, 2150, 2390, 2540, 2711, 2900, 3035
	]
	turns = TURNS
	sections = SECTIONS
	# Sector crossings are median projections of clean 2024 race laps.
	sectors = [1037, 2424]
	gates = [
		202,
		481,
		753,
		890,
		1037,
		1108,
		1227,
		1291,
		1389,
		1707,
		2043,
		2097,
		2332,
		2424,
		2479,
		2520,
		2643,
		2679,
		2874
	]
	recorded_slot = 1
	grid_range = Vector2i(3060, 3254)
	full_laps = 78
	pace_ms = 78500.
	marks = [[-1, "Your car"], [1209, "Fairmont"], [1640, "Tunnel"], [2497, "Pool"]]
	# An AI pass needs room to draw alongside before the braking zone.
	# Leave the downhill hairpin and the exit of Portier in single file.
	passing_zones = [
		Vector2i(232, 522), Vector2i(1430, 1870), Vector2i(2130, 2190), Vector2i(2985, 3180)
	]
	queue_zone = Vector2i(940, 1420)
	gantry = 3257
	gantry_height = 4.91
	panels = [
		107,
		237,
		409,
		639,
		802,
		998,
		1141,
		1255,
		1334,
		1420,
		1848,
		1955,
		2130,
		2250,
		2410,
		2566,
		2691,
		2790,
		2918,
		3030,
		3197
	]
	pit_in = 2893
	pit_out = 226
	pit_kmh = 60
	# At the fork the two roads still overlap. Reserve room for the
	# chassis and barrier on the 3.15 m side of the pit entry.
	shared_entry_end = 18.
	entry_clearance = 1.75
	limit_start = 66.
	limit_end = 422.
	merge_lane = 2.45
	merge_start = 617.
	# Within the service apron (-2.65 to -4.8 m), on the left in
	# Monaco. Reserve the separate access bay before the first pit crew.
	service_offset = -3.65
	safety_bay = 126.
	safety_offset = -4.32
	tunnel = Vector2i(1445, 1826)
	super(survey, Venues.MONACO)


func build_surface(_faces: Array):
	# The bake stores the pit first and the main deck extends under the
	# buildings. Drive against the actual street walls, not the deck edges.
	assert(length == 3277 and road.divider_start == 3244)
	widths.resize(length)
	widths.fill(5.)
	surface = Surface.new(widths)
	surface.street = true
	for i in length:
		var barrier := 5.22
		var k := posmod(i - road.divider_start, length)
		if k < road.divider.size():
			# Undo the centre allowance in weekend.median, then subtract
			# the facing and lip. The ends blend into the ordinary wall.
			barrier = minf(barrier, road.divider[k] + 1.07)
		surface.left.append(Vector4(5.22, 1., 0., 0.))
		surface.right.append(Vector4(barrier, 1., 0., 0.))
	for strip in KERBS:
		for i in range(strip[0], strip[1]):
			surface.kerbs[i][int(strip[2] > 0)] = 3.82 if strip[0] == 1184 else 3.99
	surface.build_nearest()
