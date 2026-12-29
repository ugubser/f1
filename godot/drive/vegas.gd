extends "res://drive/track.gd"
## Las Vegas 2024. Stations follow the surveyed racing line, not the
## published centre-line length. The start is ahead of the timing stripe.
const TURNS := [
	[278, -1, "01   Grand Prix Plaza", 85],
	[374, -1, "02   Pit exit", 100],
	[562, 1, "03   East Harmon", 115],
	[684, 1, "04   Koval", 145],
	[1539, 1, "05   Westchester", 80],
	[1802, -1, "06   Sphere South", 150],
	[2023, -1, "07   Sphere East", 75],
	[2076, 1, "08   Sphere North", 65],
	[2203, -1, "09   Sands", 65],
	[2692, 1, "10   Koval crossing", 175],
	[2956, -1, "11   Wynn", 185],
	[3186, -1, "12   The Palazzo", 60],
	[3947, -1, "13   Las Vegas Blvd", 295],
	[5122, -1, "14   Harmon entry", 80],
	[5183, 1, "15   CityCenter", 85],
	[5242, -1, "16   Harmon exit", 115],
	[5993, -1, "17   Pit entry", 165],
]
const SECTIONS := [
	{
		"name": "Grand Prix Plaza",
		"turns": "T1–2",
		"start": 40,
		"finish": 464,
		"kmh": 230,
		"turn": 0
	},
	{"name": "East Harmon", "turns": "T3–4", "start": 464, "finish": 895, "kmh": 125, "turn": 2},
	{"name": "Koval", "turns": "T5", "start": 1060, "finish": 1675, "kmh": 235, "turn": 4},
	{"name": "Sphere", "turns": "T6–9", "start": 1675, "finish": 2320, "kmh": 155, "turn": 5},
	{"name": "Sands", "turns": "T10–12", "start": 2400, "finish": 3363, "kmh": 180, "turn": 9},
	{"name": "The Strip", "turns": "T13–16", "start": 3670, "finish": 5410, "kmh": 240, "turn": 12},
	{"name": "Pit straight", "turns": "T17", "start": 5500, "finish": 6125, "kmh": 205, "turn": 16}
]


func _init(survey: Road):
	event = "Las Vegas Grand Prix"
	approach = 6040
	rolling_kmh = 205.
	checkpoints = [
		75,
		197,
		452,
		628,
		830,
		1200,
		1420,
		1650,
		1890,
		2140,
		2345,
		2580,
		2850,
		3050,
		3320,
		3690,
		4070,
		4515,
		4910,
		5395,
		5690,
		5865,
		6100
	]
	turns = TURNS
	sections = SECTIONS
	# Median clean split crossings in session 9644. The last corner is
	# bypassed in the lane, so the final mandatory gate precedes the fork.
	sectors = [1675, 3363]
	gates = [
		302,
		402,
		588,
		738,
		1565,
		1675,
		1825,
		2043,
		2100,
		2230,
		2720,
		2982,
		3210,
		3363,
		3985,
		4560,
		5150,
		5196,
		5290,
		5810
	]
	recorded_slot = 4
	grid_range = Vector2i(6050, 84)
	full_laps = 50
	pace_ms = 99000.
	marks = [[-1, "Your car"], [1512, "Sphere"], [4245, "Strip"], [5140, "Harmon"]]
	passing_zones = [
		Vector2i(0, 140),
		Vector2i(802, 1370),
		Vector2i(1680, 1840),
		Vector2i(2330, 2570),
		Vector2i(3360, 4910),
		Vector2i(5380, 5760),
		Vector2i(6085, 6154)
	]
	queue_zone = Vector2i(1980, 2250)
	gantry = 68
	gantry_height = 6.066
	panels = [
		116,
		232,
		342,
		485,
		631,
		820,
		1090,
		1350,
		1500,
		1630,
		1785,
		1930,
		2054,
		2144,
		2270,
		2470,
		2640,
		2860,
		3090,
		3250,
		3470,
		3730,
		3930,
		4150,
		4394,
		4680,
		4905,
		5060,
		5170,
		5330,
		5580,
		5810,
		5948,
		6088
	]
	# Match the forks, signal poles and garage paint in vegas_road and
	# vegas_pits. The release signal is on the left before Turn 1.
	pit_side = -1.
	pit_in = 5879
	pit_out = 416
	pit_kmh = 80
	# The fast line continues into T17 alongside the start of the lane.
	# Move across the wide straight before braking for the pit bend.
	pit_approach_distance = 365.
	pit_approach_lane = -4.1
	shared_entry_end = 63.
	entry_clearance = 2.
	limit_start = 188.
	limit_end = 503.
	merge_lane = -2.55
	merge_start = 602.
	service_offset = -5.45
	safety_bay = 211.
	safety_offset = -5.67
	super(survey, Venues.VEGAS)


func build_surface(faces: Array):
	assert(length == 6155 and road.banking.size() == 13632)
	build_street_surface(faces, 8)
