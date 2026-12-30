extends "res://drive/track.gd"
## Baku 2024. Stations follow the measured lap through the old town, including
## both sides of the divided boulevard. Approach speeds are driving guides.
const TURNS := [
	[271, -1, "01   Azadlıq", 95],
	[610, -1, "02   Səfərəliyeva", 90],
	[1474, -1, "03   Bülbül", 85],
	[1699, 1, "04   Xaqani", 80],
	[2035, -1, "05   Muzey Mərkəzi", 90],
	[2093, 1, "06   Sahil", 80],
	[2480, 1, "07   Qoşa Qala", 65],
	[2678, -1, "08   Castle entry", 100],
	[2705, -1, "09   Qala divarı", 110],
	[2734, -1, "10   Kiçik Qala", 110],
	[2782, 1, "11   Qoşa Qala", 80],
	[2839, -1, "12   Sabir", 85],
	[3242, -1, "13   İstiqlaliyyət", 260],
	[3470, -1, "14   Metro", 275],
	[3693, -1, "15   Filarmoniya", 85],
	[4053, -1, "16   Azneft", 105],
	[4242, 1, "17   Dənizkənarı", 225],
	[4481, -1, "18   Qız Qalası", 280],
	[4636, 1, "19   Muğam", 290],
	[4949, 1, "20   Neftçilər", 305],
]
const SECTIONS := [
	{"name": "Azadlıq", "turns": "T1–2", "start": 40, "finish": 785, "kmh": 245, "turn": 0},
	{"name": "Bülbül", "turns": "T3–4", "start": 1100, "finish": 1800, "kmh": 260, "turn": 2},
	{"name": "Sahil", "turns": "T5–7", "start": 1800, "finish": 2540, "kmh": 175, "turn": 4},
	{"name": "Castle", "turns": "T8–12", "start": 2540, "finish": 2980, "kmh": 135, "turn": 7},
	{"name": "Hillcrest", "turns": "T13–15", "start": 2980, "finish": 3820, "kmh": 180, "turn": 12},
	{"name": "Azneft", "turns": "T16–17", "start": 3820, "finish": 4310, "kmh": 175, "turn": 15},
	{"name": "Boulevard", "turns": "T18–20", "start": 4310, "finish": 5420, "kmh": 245, "turn": 17},
]


func _init(survey: Road):
	event = "Azerbaijan Grand Prix"
	approach = 5760
	rolling_kmh = 245.
	checkpoints = [
		55,
		155,
		385,
		518,
		715,
		954,
		1210,
		1340,
		1560,
		1800,
		1910,
		2200,
		2360,
		2540,
		2610,
		2810,
		2980,
		3110,
		3355,
		3560,
		3820,
		3945,
		4150,
		4310,
		4550,
		4775,
		5110,
		5350,
		5530,
		5760,
		5890
	]
	turns = TURNS
	sections = SECTIONS
	# Median sector crossings from session 9598. Gate 5510 is shared by
	# both routes before the pit fork. A pit visit still crosses the stripe.
	sectors = [1991, 4004]
	gates = [
		312,
		655,
		1000,
		1512,
		1740,
		1991,
		2062,
		2120,
		2510,
		2694,
		2720,
		2755,
		2804,
		2870,
		3280,
		3520,
		3730,
		4004,
		4110,
		4300,
		4550,
		4710,
		5000,
		5510
	]
	recorded_slot = 1
	grid_range = Vector2i(5870, 80)
	full_laps = 51
	pace_ms = 109500.
	marks = [[-1, "Your car"], [2615, "Castle"], [3660, "Downhill"], [4480, "Boulevard"]]
	passing_zones = [
		Vector2i(0, 135),
		Vector2i(358, 502),
		Vector2i(724, 1280),
		Vector2i(1770, 1900),
		Vector2i(2980, 3460),
		Vector2i(4130, 4380),
		Vector2i(5080, 5490),
		Vector2i(5740, 5961)
	]
	queue_zone = Vector2i(2370, 2940)
	gantry = 83
	gantry_height = 5.806
	panels = [
		104,
		222,
		379,
		556,
		720,
		975,
		1190,
		1390,
		1550,
		1660,
		1850,
		2010,
		2140,
		2300,
		2445,
		2610,
		2760,
		2868,
		3070,
		3205,
		3430,
		3640,
		3830,
		4005,
		4180,
		4400,
		4600,
		4800,
		5010,
		5230,
		5440,
		5630,
		5810,
		5930
	]
	# The entry splits on Neftçilər. The exit takes its own tight left
	# inside T1, passing through the divider opening after station 402.
	pit_side = -1.
	pit_in = 5625
	pit_out = 497
	pit_kmh = 80
	pit_approach_distance = 365.
	pit_approach_lane = -3.9
	shared_entry_end = 78.
	entry_clearance = 2.
	limit_start = 200.
	limit_end = 548.
	merge_lane = -2.65
	merge_start = 728.
	service_offset = -5.
	safety_bay = 226.
	safety_offset = -5.
	super(survey, Venues.BAKU)


func build_surface(faces: Array):
	assert(length == 5962 and road.banking.is_empty())
	build_street_surface(faces, 1)
