extends RefCounted
## The Blender surveys. Calendar registers other sessions against these reference frames.
const MONACO := 9523
const VEGAS := 9644
const SINGAPORE := 9606
const BAKU := 9598
const MIAMI := 9507
const MELBOURNE := 9488
const DISTRICTS := ["west", "east", "north", "south", "props"]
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
	["Pit lane", Vector3(-86, 9.4, 84), Vector3(-40, 9, 30), 68.],
	["Koval floodlights", Vector3(-255, 9, -773), Vector3(-254, 6, -507), 42.],
]

const RACES := {
	MONACO:
	{
		"slug": "monaco",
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
		"radii": [341., 238., 438., 295., 218., 1940.],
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
			["Flyer · capsules", Vector3(-196, 105, 303), Vector3(-105, 87, 258), 81.],
		]
	},
	BAKU:
	{
		"slug": "baku",
		"title": "BAKU",
		"night": false,
		"seats": {2: 43, 20: 50},
		"sections": DISTRICTS,
		"radii": [39., 22., 110., 280., 495., 2360.],
		"details":
		[
			["Government House", Vector3(55, 36, -60), Vector3(5, 20, -173), 83.],
			["Flame Towers", Vector3(-2561, 211, 1750), Vector3(-2300, 120, 1380), 55.],
			["Qız Qalası", Vector3(-1378, 41, 788), Vector3(-1359, 17, 727), 47.],
			["Icherisheher", Vector3(-1411, 52, 458), Vector3(-1360, 13, 418), 69.],
		]
	},
	MIAMI:
	{
		"slug": "miami",
		"title": "MIAMI",
		"night": false,
		"seats": {},
		"sections": DISTRICTS,
		"radii": [502., 185., 130., 23., 34., 1570.],
		"details":
		[
			["Stadium roof", Vector3(80, 108, 266), Vector3(-147, 26, 131), 69.],
			["Marina boardwalk", Vector3(-543, 26, 310), Vector3(-631, 6, 266), 70.],
			["Beach Club", Vector3(583, 56, 279), Vector3(672, 8, 198), 75.],
			["Freeway interchange", Vector3(850, 90, 66), Vector3(750, 9, 0), 72.],
		]
	},
	MELBOURNE:
	{
		"slug": "melbourne",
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
	}
}


static func directory(id: int) -> String:
	return "res://art/" if id == MONACO else "res://art/%s/" % RACES[id].slug
