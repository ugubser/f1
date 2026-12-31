extends "res://drive/track.gd"
## Monaco 2024. The timing stripe lies between the front row and Sainte
## Dévote. The service apron is left of the fast lane, behind the divider.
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
