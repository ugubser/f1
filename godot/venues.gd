extends RefCounted
## The Blender surveys. Calendar registers other sessions against these reference frames.
const MONACO := 9523
const VEGAS := 9644
const SINGAPORE := 9606
const BAKU := 9598
const MIAMI := 9507
const MELBOURNE := 9488
const SHANGHAI := 9673
const SUZUKA := 9496
const MONTREAL := 9531
const BARCELONA := 9539
const SPIELBERG := 9550
const SILVERSTONE := 9558
const SPA := 9574
const HUNGARORING := 9566
const ZANDVOORT := 9582
const MONZA := 9590
const MADRID := 11369
const SEPANG := 11731
const AUSTIN := 9617
const MEXICO := 9625
const INTERLAGOS := 9636
const LUSAIL := 9655
const ABUDHABI := 9662
const BAHRAIN := 9472
const JEDDAH := 9480
const IMOLA := 9515
const SHANGHAI_2026 := 11245
const DISTRICTS := ["west", "east", "north", "south", "props"]
const SHANGHAI_DETAILS := [
	["Pit entry", Vector3(739, 38, -104), Vector3(652, 2, -158), 66.],
	["Garage frontage", Vector3(278, 4.2, -80), Vector3(185, 5, -68), 61.],
	["Water garden", Vector3(165, 12, -225), Vector3(134, 3, -162), 66.],
	["Hairpin", Vector3(912, 27, 165), Vector3(869, 6, 83), 65.],
]
const SHANGHAI_STUDY := {
	"slug": "shanghai",
	"park_sun": Vector3(440, -510, -356),
	"asphalt": Vector3(.31, .32, .36),
	"title": "SHANGHAI",
	"night": false,
	"seats": {},
	"sections": DISTRICTS,
	"radii": [181., 418., 280., 191., 206., 1780.],
	"details": SHANGHAI_DETAILS
}
const MONACO_DETAILS := [
	["Fairmont flags", Vector3(179, 27.7, -96), Vector3(188, 28.3, -85), 66.0],
	["Moorings", Vector3(-336, 10, 367), Vector3(-298, 6, 326), 60.0],
	["Tabac", Vector3(-431, 6, 380), Vector3(-447, 5.9, 396), 59.0],
	["Casino clock", Vector3(30, 55, -64), Vector3(56, 53.4, -26), 65.],
	["Louis II", Vector3(208, 9, 70), Vector3(192, 8, 96), 70.],
	["Swimming pool", Vector3(-435, 15, 574), Vector3(-413, 2, 535), 63.],
	["La Rascasse", Vector3(-347, 13, 782), Vector3(-330, 4.9, 759), 72.],
	["Pit lane", Vector3(-407, 7.6, 642), Vector3(-421, 4, 594), 58.]
]
const VEGAS_DETAILS := [
	["Sphere · Koval", Vector3(108, 16, -1174), Vector3(-77, 35, -1262), 68.],
	["Bellagio · Fountain Club", Vector3(-1088, 48, -235), Vector3(-1300, 48, -314), 82.],
	["Boulevard · southbound", Vector3(-1063, 19, -538), Vector3(-1070, 20, -398), 65.],
	["Koval floodlights", Vector3(-255, 9, -773), Vector3(-254, 6, -507), 42.],
]

const RACES := {
	MONACO:
	{
		"slug": "monaco",
		"asphalt": Vector3(.37, .39, .43),
		"park_sun": Vector3(311, -489, -336),
		"title": "MONACO",
		"night": false,
		"seats": {},
		"sections": ["coast", "casino", "tunnel", "port", "pits", "props"],
		"radii": [40.7, 54.2, 173.0, 20.0, 23.0, 1449.0],
		"details": MONACO_DETAILS
	},
	VEGAS:
	{
		"slug": "vegas",
		"title": "LAS VEGAS",
		"night": true,
		"seats": {2: 43, 3: 30},
		"sections": ["strip", "sphere", "paddock", "koval", "props"],
		"radii": [336., 277., 309., 301., 364., 2728.],
		"details": VEGAS_DETAILS
	},
	SINGAPORE:
	{
		"slug": "singapore",
		"title": "SINGAPORE",
		"night": true,
		"seats": {2: 43},
		"sections": DISTRICTS,
		"radii": [50., 270., 852., 175., 43., 1720.],
		"details":
		[
			["Helix Bridge", Vector3(-354, 42, 343), Vector3(-466, 9, 489), 65.],
			["ArtScience Museum", Vector3(-672, 42, 527), Vector3(-530, 26, 655), 54.],
			["SkyPark", Vector3(-640, 230, 666), Vector3(-400, 178, 926), 61.],
			["Flyer · capsules", Vector3(-196, 105, 303), Vector3(-113.375, 90, 258), 81.],
		]
	},
	BAKU:
	{
		"slug": "baku",
		"title": "BAKU",
		"night": false,
		"seats": {2: 43, 20: 50},
		"sections": DISTRICTS,
		"center": Vector2(-850, 370),
		"park_sun": Vector3(580, -291, -161),
		"asphalt": Vector3(.34, .36, .394),
		"radii": [519., 47., 183., 199., 242., 2000.],
		"details":
		[
			["Government House", Vector3(65, 68, -45), Vector3(-48, 27, -122), 58.],
			["Flame Towers", Vector3(-1760, 192, 1670), Vector3(-2277, 156, 1410), 48.],
			["Qız Qalası", Vector3(-1273, 52, 766), Vector3(-1359, 14, 727), 42.],
			["Qoşa Qala", Vector3(-1451, 16, 401), Vector3(-1438, 14, 435), 67.],
		]
	},
	MIAMI:
	{
		"slug": "miami",
		"park_sun": Vector3(284, -568, -154),
		"asphalt": Vector3(.34, .36, .396),
		"title": "MIAMI",
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"radii": [381., 107., 215., 234., 49., 1780.],
		"details":
		[
			["Stadium roof", Vector3(-32, 161, 290), Vector3(-147, 30, 131), 67.],
			["Marina boardwalk", Vector3(-671, 12, 251), Vector3(-641, 3, 217), 70.],
			["Beach Club", Vector3(581, 46, 239), Vector3(626, 6, 199), 67.],
			["Freeway interchange", Vector3(925, 113, 49), Vector3(747, 9, -23), 65.],
		]
	},
	MELBOURNE:
	{
		"slug": "melbourne",
		"park_sun": Vector3(600, -452, 340),
		"asphalt": Vector3(.39, .41, .47),
		"title": "MELBOURNE",
		"night": false,
		"seats": {2: 0},  # One Williams entered the 2024 race.
		"sections": DISTRICTS,
		"radii": [113., 106., 95., 86., 197., 1656.],
		"details":
		[
			["Pit gantry", Vector3(-36, 9, -35), Vector3(78, 6, 59), 52.],
			["Lake crossing", Vector3(385, 119, -215), Vector3(92, 4, -243), 65.],
			["St Kilda Road", Vector3(372, 14, -174), Vector3(677, 22, -209), 55.],
			["Pit entry", Vector3(307, 13, 373), Vector3(396, 3, 323), 67.],
		]
	},
	SHANGHAI: SHANGHAI_STUDY,
	SHANGHAI_2026: SHANGHAI_STUDY,
	SUZUKA:
	{
		"slug": "suzuka",
		"title": "SUZUKA",
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"center": Vector2(-721, -49),
		"park_sun": Vector3(428, -537, -249),
		"asphalt": Vector3(.33, .35, .39),
		"crossing": Vector2i(2505, 4864),
		"radii": [233., 221., 350., 145., 195., 1965.],
		"details":
		[
			["Pit terrace", Vector3(-14, 21, -22), Vector3(-95, 22, -61), 60.],
			["Wheel", Vector3(-239, 42, -243), Vector3(-129, 62, -295), 52.],
			["Underpass", Vector3(-871, 29, -29), Vector3(-884, 29, -71), 72.],
			["Hairpin", Vector3(-862, 66, -378), Vector3(-899, 39, -424), 62.],
		]
	},
	MONTREAL:
	{
		"slug": "montreal",
		"title": "MONTRÉAL",
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"center": Vector2(-215, -440),
		"park_sun": Vector3(285, -486, -348),
		"asphalt": Vector3(.31, .32, .36),
		"radii": [220., 193., 198., 226., 157., 1600.],
		"details":
		[
			["Pit lane", Vector3(44, 4.1, 145), Vector3(18, 8.4, 45), 66.],
			["Biosphère", Vector3(-235, 84, -1230), Vector3(-574, 28, -1373), 52.],
			["Casino", Vector3(32, 79, -556), Vector3(-193, 15, -401), 58.],
			["Olympic Basin", Vector3(202, 123, 642), Vector3(-141, 4, -583), 62.],
		]
	},
	BARCELONA:
	{
		"slug": "barcelona",
		"title": "BARCELONA",
		"cloud_cover": true,
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"center": Vector2(-271, 59),
		"park_sun": Vector3(269, -662, -332),
		"asphalt": Vector3(.385, .387, .419),
		"radii": [220., 247., 264., 199., 176., 1870.],
		"details":
		[
			["Pit wall", Vector3(60, 13, -115), Vector3(-8, 16, -27), 61.],
			["Rooftop", Vector3(-165, 35, -208), Vector3(-43, 41, -246), 58.],
			["Campsa", Vector3(-380, 75, -104), Vector3(-410, 27, 12), 69.],
			["Stadium", Vector3(-28, 68, -253), Vector3(-162, 35, -410), 60.],
		]
	},
	SPIELBERG:
	{
		"slug": "spielberg",
		"title": "SPIELBERG",
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"center": Vector2(-228, -308),
		"park_sun": Vector3(339, -639, -244),
		"asphalt": Vector3(.409, .413, .431),
		"radii": [240., 287., 230., 180., 280., 1960.],
		"details":
		[
			["Start–Ziel", Vector3(102, 15, -34), Vector3(32, 16, 24), 64.],
			["Spielberg bull", Vector3(-315, 35, -330), Vector3(-304, 33, -359), 65.],
			["Lauda", Vector3(-272, 38, 118), Vector3(-335, 19, 58), 60.],
			["Rindt", Vector3(427, 53, -381), Vector3(353, 17, -332), 57.],
		]
	},
	SILVERSTONE:
	{
		"slug": "silverstone",
		"cloud_cover": true,
		"title": "SILVERSTONE",
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"center": Vector2(-88, 819),
		"park_sun": Vector3(324, -572, -288),
		"asphalt": Vector3(.402, .408, .424),
		"radii": [259., 347., 340., 372., 348., 2120.],
		"details":
		[
			["The Wing", Vector3(-575, 12, 1165), Vector3(-492, 15, 1140), 61.],
			["Village", Vector3(46, 36, 634), Vector3(122, 11, 702), 62.],
			["Copse", Vector3(328, 39, 102), Vector3(233, 11, -4), 56.],
			["Club", Vector3(-670, 42, 1402), Vector3(-579, 3, 1319), 52.],
		]
	},
	SPA:
	{
		"slug": "spa",
		"title": "SPA",
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"center": Vector2(253, 813),
		"park_sun": Vector3(-335, -516, -288),
		"asphalt": Vector3(.351, .357, .367),
		"radii": [288., 394., 389., 399., 422., 2260.],
		"details":
		[
			["La Source", Vector3(-177, 99, -244), Vector3(-89, 55, -191), 52.],
			["Eau Rouge", Vector3(272, 64, 152), Vector3(437, 32, 216), 59.],
			["Raidillon", Vector3(428, 76, 457), Vector3(496, 47, 337), 63.],
			["Pouhon", Vector3(501, 81, 1047), Vector3(441, 22, 1117), 54.],
		]
	},
	HUNGARORING:
	{
		"slug": "hungaroring",
		"title": "HUNGARORING",
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"rebuild": 2025,
		"center": Vector2(266, -306),
		"park_sun": Vector3(-239, -552, -317),
		"asphalt": Vector3(.309, .308, .318),
		"radii": [271., 302., 354., 291., 306., 1190.],
		"details":
		[
			["Pit complex", Vector3(318, 76, 297), Vector3(146, 39, 116), 57.],
			["Turn 2 bowl", Vector3(108, 68, -12), Vector3(176, 17, -76), 56.],
			["Chicane", Vector3(502, 64, -791), Vector3(564, 27, -714), 55.],
			["Helipads", Vector3(507, 78, 337), Vector3(382, 34, 222), 59.],
			["Grandstand", Vector3(152, 46, 111), Vector3(168, 46, 148), 82.],
			["Garage row", Vector3(166, 38, 118), Vector3(58, 45, 8), 58.],
			["Pit roof", Vector3(26, 72, -12), Vector3(174, 42, 136), 71.],
			["Air ambulance", Vector3(407.21, 39.45, 235.36), Vector3(404.54, 34.73, 224.08), 62.],
		]
	},
	ZANDVOORT:
	{
		"slug": "zandvoort",
		"title": "ZANDVOORT",
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"center": Vector2(340, 44),
		"park_sun": Vector3(208, -575, -293),
		"cloud_cover": true,
		"asphalt": Vector3(.318, .318, .329),
		"radii": [214., 305., 248., 326., 255., 1130.],
		"details":
		[
			["Tarzan", Vector3(117, 48, -313), Vector3(187, 8, -357), 60.],
			["Hugenholtz", Vector3(113, 35, 35), Vector3(63, 6, 23), 56.],
			["Dunes", Vector3(542, 56, 13), Vector3(672, 12, -49), 58.],
			["Arie Luyendyk", Vector3(-32, 47, 336), Vector3(-111, 11, 351), 59.],
		]
	},
	MONZA:
	{
		"slug": "monza",
		"title": "MONZA",
		"night": false,
		"seats": {2: 43},
		"sections": DISTRICTS,
		"center": Vector2(581, -291),
		"park_sun": Vector3(310, -568, -340),
		"asphalt": Vector3(.298, .301, .319),
		"radii": [228., 332., 260., 361., 292., 1520.],
		"details":
		[
			["Podio", Vector3(-50, 23, 327), Vector3(-16, 9, 262), 58.],
			["Rettifilo", Vector3(72, 47, -736), Vector3(76, 9, -603), 57.],
			["Serraglio", Vector3(689, 45, -629), Vector3(620, 8, -645), 60.],
			["Parabolica", Vector3(187, 78, 882), Vector3(83, 1, 749), 60.],
		]
	},
	MADRID:
	{
		"slug": "madrid",
		"title": "MADRID",
		"year": 2026,
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"center": Vector2(-157, -807),
		"park_sun": Vector3(335, -477, -303),
		"asphalt": Vector3(.305, .302, .322),
		"radii": [210., 260., 238., 295., 228., 1420.],
		"details":
		[
			["La Bandera", Vector3(-230, 56, 166), Vector3(-279, 23, 63), 61.],
			["M-11", Vector3(-688, 41, -933), Vector3(-617, 17, -815), 58.],
			["La Monumental", Vector3(-706, 38, -1576), Vector3(-601, 15, -1626), 74.],
			["IFEMA", Vector3(447, 62, -426), Vector3(267, 4, -306), 58.],
		]
	},
	SEPANG:
	{
		"slug": "sepang",
		"title": "SEPANG",
		# Authored drying curve in replay seconds. Only applied to session 11731.
		"wetness": [Vector2(392., 1.), Vector2(1200., 0.)],
		"cloud_cover": true,
		"year": 2026,
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"center": Vector2(230, -50),
		"park_sun": Vector3(253, -551, -200),
		"asphalt": Vector3(.301, .294, .285),
		"radii": [215., 232., 265., 239., 245., 1200.],
		"details":
		[
			["Paddock Club", Vector3(231, 31, -24), Vector3(110, 20, -33), 66.],
			["Genting", Vector3(263, 62, -152), Vector3(367, 16, -218), 67.],
			["F", Vector3(747, 37, -33), Vector3(824, 29, -84), 80.],
			["Penang", Vector3(397, 28, 93), Vector3(532, 24, 26), 63.],
		]
	},
	AUSTIN:
	{
		"slug": "austin",
		"title": "AUSTIN",
		"night": false,
		"seats": {2: 43, 3: 30},
		"sections": DISTRICTS,
		"center": Vector2(540, -310),
		"park_sun": Vector3(183, -510, -408),
		"asphalt": Vector3(.234, .235, .251),
		"radii": [165., 220., 255., 295., 168., 1340.],
		"details":
		[
			["Grand Plaza", Vector3(-102, 120, -674), Vector3(64, 14, -423), 57.],
			["Observation deck", Vector3(187, 90, -244), Vector3(170, 79, -276), 55.],
			["Paddock", Vector3(20, 61, 123), Vector3(-126, 12, -133), 68.],
			["Turn 11", Vector3(1523, 59, -807), Vector3(1444, 16, -837), 76.],
		]
	},
	MEXICO:
	{
		"slug": "mexico",
		"title": "MEXICO CITY",
		"night": false,
		"rebuild": 2024,
		"seats": {2: 43, 3: 30},
		"sections": DISTRICTS,
		"center": Vector2(465, 407),
		"park_sun": Vector3(218, -550, -383),
		"asphalt": Vector3(.265, .262, .272),
		"radii": [172., 243., 254., 282., 208., 1225.],
		"details":
		[
			["Foro Sol", Vector3(-35, 53, 149), Vector3(-174, 13, 115), 62.],
			["Peraltada", Vector3(-263, 33, 137), Vector3(-232, 8, 44), 68.],
			["Harp Helú", Vector3(815, 72, 24), Vector3(921, 15, 226), 65.],
			["The Esses", Vector3(866, 79, 585), Vector3(715, 4, 619), 66.],
		]
	},
	INTERLAGOS:
	{
		"slug": "interlagos",
		"title": "SÃO PAULO",
		"night": false,
		"seats": {2: 43, 3: 30, 18: 0, 20: 50, 23: 0},
		"sections": DISTRICTS,
		"center": Vector2(261, -219),
		"park_sun": Vector3(-233, -505, -322),
		"cloud_cover": true,
		# Estimated standing water, indexed by the 2024 race clock.
		# Rain intensifies before the stoppage. The surface remains
		# damp after the final wet sensor report and through the finish.
		"wetness":
		[
			Vector2(0., .78), Vector2(930., .59), Vector2(1850., .66),
			Vector2(2575., .96), Vector2(2844., 1.), Vector2(3929., .96),
			Vector2(4358., .83), Vector2(5189., .67), Vector2(5549., .65),
			Vector2(6149., .60), Vector2(7614., .38),
		],
		"asphalt": Vector3(.251, .253, .268),
		"radii": [158., 212., 237., 270., 205., 1180.],
		"details":
		[
			["Senna S", Vector3(204, 87, 351), Vector3(131, 37, 270), 67.],
			["Reta Oposta", Vector3(418, 71, 72), Vector3(537, 22, -81), 65.],
			["Descida do Lago", Vector3(450, 81, -630), Vector3(548, 7, -474), 67.],
			["Junção", Vector3(265, 88, -825), Vector3(357, 14, -704), 62.],
		]
	},
	LUSAIL:
	{
		"slug": "lusail",
		"title": "LUSAIL",
		"night": true,
		"seats": {2: 43, 3: 30},
		"sections": DISTRICTS,
		"center": Vector2(405, -158),
		"radii": [188., 203., 236., 198., 183., 1140.],
		"details":
		[
			["Paddock Club", Vector3(-134, 49, -230), Vector3(-19, 10, -88), 65.],
			["Lusail Hill", Vector3(-291, 53, -513), Vector3(-160, 8, -429), 66.],
			["Double right", Vector3(525, 79, -1006), Vector3(444, 8, -869), 62.],
			["Triple right", Vector3(1171, 106, 54), Vector3(997, 5, 63), 66.],
		]
	},
	ABUDHABI:
	{
		"slug": "abudhabi",
		"crossing": Vector2i(5988, 384),
		"title": "YAS MARINA",
		"night": true,
		"seats": {2: 43, 3: 30, 31: 61},
		"sections": DISTRICTS,
		"center": Vector2(10, -100),
		"radii": [184., 212., 185., 182., 216., 1060.],
		"details":
		[
			["Shams Tower", Vector3(268, 68, -176), Vector3(328, 17, -43), 67.],
			["North hairpin", Vector3(-69, 44, -868), Vector3(-2, 8, -966), 68.],
			["The marina", Vector3(316, 70, 510), Vector3(145, 7, 345), 65.],
			["Gridshell", Vector3(-35, 27, 467), Vector3(100, 19, 304), 65.],
		]
	},
	BAHRAIN:
	{
		"slug": "bahrain",
		"title": "SAKHIR",
		"night": true,
		"seats": {},
		"sections": DISTRICTS,
		"center": Vector2(368, 30),
		"radii": [171., 143., 190., 198., 195., 855.],
		"details":
		[
			["Sakhir Tower", Vector3(-69, 36, -308), Vector3(74, 21, -415), 58.],
			["University", Vector3(330, 47, -649), Vector3(163, 3, -540), 61.],
			["Beyon", Vector3(307, 40, -89), Vector3(142, 9, -112), 67.],
			["Victory", Vector3(93, 52, 704), Vector3(55, 6, 589), 64.],
		]
	},
	JEDDAH:
	{
		"slug": "jeddah",
		"title": "JEDDAH",
		"night": true,
		"seats": {55: 38},
		"sections": DISTRICTS,
		"center": Vector2(-143, -756),
		"radii": [227.7, 185.9, 246.1, 369.3, 397.4, 2830.6],
		"details":
		[
			["Golden Tower", Vector3(-273, 84, -246), Vector3(-77, 93, -416), 89.],
			["Central", Vector3(-465, 39, -1209), Vector3(-305, 6, -1280), 63.],
			["Yacht Club", Vector3(-617, 63, -2310), Vector3(-416, 10, -2198), 69.],
			["Lagoon", Vector3(-281, 66, 268), Vector3(-83, 6, 203), 61.],
		]
	},
	IMOLA:
	{
		"slug": "imola",
		"title": "IMOLA",
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"center": Vector2(-232, 357),
		"park_sun": Vector3(410, -515, -253),
		"asphalt": Vector3(.284, .283, .287),
		"radii": [167., 198., 288., 252., 196., 1617.],
		"details":
		[
			["Santerno", Vector3(-733, 92, -112), Vector3(-699, 7, 66), 74.],
			["Tosa", Vector3(-1022, 76, 754), Vector3(-1162, 12, 817), 66.],
			["Acque Minerali", Vector3(-393, 67, 454), Vector3(-483, 15, 358), 69.],
			["Rivazza", Vector3(575, 73, -39), Vector3(445, 15, 30), 74.],
		]
	},
}


static func reference_year(id: int) -> int:
	# The alternate Shanghai survey shares the same static districts.
	return 2026 if id == SHANGHAI_2026 else RACES.get(id, {}).get("year", 2024)


## Only load the optional district that was standing during this session.
static func era(id: int, year: int) -> String:
	var rebuilt: int = RACES.get(id, {}).get("rebuild", 0)
	if not rebuilt:
		return ""
	return "modern" if year >= rebuilt else "classic"


static func directory(id: int) -> String:
	return "res://art/" if id == MONACO else "res://art/%s/" % RACES[id].slug


static func survey(id: int) -> Dictionary:
	var file := directory(id) + str(RACES[id].slug) + ".json"
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file))
	# A second survey shares the buildings and physical asphalt, never a pit
	# trace, timing line or director sequence from a different year.
	var other: Dictionary = data.get("variants", {}).get(str(id), {})
	data.erase("variants")
	if other:
		data.merge(other, true)
		data.shots_file = "shots-%d.json" % id
	if not data.pit.is_empty():
		var pit_file := "res://art/%s/pit.json" % RACES[id].slug
		data.merge(JSON.parse_string(FileAccess.get_file_as_string(pit_file)), true)
	return data
