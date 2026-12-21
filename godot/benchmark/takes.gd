extends RefCounted
## Offline camera rails, never an API/replay or a lap record. Times refer to
## the public edits, stations to the model. See VISUALS.md for the cue sheet.
const Venues = preload("res://venues.gd")
const Rig = preload("res://drive/driver_camera.gd")
const MONZA = Venues.MONZA
const MONACO = Venues.MONACO
const SINGAPORE = Venues.SINGAPORE
const VIEWS := ["TV pod", "Drive", "Chase"]
# Forward, height, pitch down, vertical lens. Fitted to the 16:9 onboards.
const MOUNTS := {
	MONZA: Vector4(-.404, 1.205, 20.95, 50.53),
	MONACO: Vector4(-.536, 1.217, 18.8, 46.62),
	SINGAPORE: Vector4(-.449, 1.219, 20.9, 49.49),
}
# Short groups of [film seconds, station]. Use sparse survey anchors on
# straights and time the near-field landmarks by eye at the turns. Adjacent
# secants share a harmonic tangent, so scrubbing and looping are stateless.
const RETTIFILO := [
	[9.6, 365],
	[11.6, 534],
	[13.76, 720],
	[14.48, 770],
	[15.35, 820],
	[16., 851],
	[16.72, 875],
	[17.35, 899],
	[18.45, 931],
	[19.2, 955]
]
const TAKES := [
	{
		"venue": MONZA,
		"title": "Rettifilo",
		"light": "Daylight",
		"cues": RETTIFILO,
		"still": 14.,
		"wet": false
	},
	{
		"venue": MONZA,
		"title": "Rettifilo",
		"light": "Rain study",
		"cues": RETTIFILO,
		"still": 14.,
		"wet": true
	},
	{
		"venue": MONZA,
		"title": "Serraglio",
		"light": "Daylight",
		"cues":
		[
			[50., 2988],
			[51.756, 3120],
			[54.022, 3294],
			[56.97, 3538],
			[58.78, 3694],
			[59.95, 3794],
			[60.7, 3847],
			[61.6, 3901]
		],
		"still": 56.5,
		"wet": false
	},
	{
		"venue": MONACO,
		"title": "Fairmont",
		"light": "Sun & shade",
		"cues":
		[
			[24.4, 1056],
			[25.68, 1087],
			[26.6, 1111],
			[28.15, 1160],
			[29.08, 1182],
			[30.35, 1206],
			[31.24, 1218],
			[32.5, 1240],
			[33.6, 1269]
		],
		"still": 29.,
		"wet": false
	},
	{
		"venue": MONACO,
		"title": "Tunnel",
		"light": "Under cover",
		"cues":
		[
			[37., 1374],
			[38.813, 1440],
			[40.312, 1520],
			[42.103, 1640],
			[42.934, 1701],
			[44.199, 1800],
			[45.8, 1922]
		],
		"still": 43.,
		"wet": false
	},
	{
		"venue": SINGAPORE,
		"title": "Anderson Bridge",
		"light": "Floodlights",
		"cues":
		[
			[50.6, 2640],
			[52., 2690],
			[53.76, 2773],
			[54.1, 2790],
			[55.4, 2861],
			[56.1, 2894],
			[57., 2924],
			[57.88, 2940],
			[59.4, 2972]
		],
		"still": 56.,
		"wet": false
	},
	{
		"venue": SINGAPORE,
		"title": "Pit straight",
		"light": "Floodlights",
		"cues": [[84., 4352], [85.468, 4440], [87.05, 4547], [88.95, 4664], [90.8, 4800]],
		"still": 90.4,
		"wet": false
	},
]

var spec: Dictionary
var start: float
var end: float
var curve := Curve.new()
var rig := Rig.new()


func _init(index: int):
	spec = TAKES[index]
	var cues: Array = spec.cues
	start = cues.front()[0]
	end = cues.back()[0]
	curve.max_domain = end
	curve.max_value = cues.back()[1]
	for i in cues.size():
		var before := rate(cues, maxi(0, i - 1))
		var after := rate(cues, mini(i, cues.size() - 2))
		var slope := 2. * before * after / (before + after)
		curve.add_point(Vector2(cues[i][0], cues[i][1]), slope, slope)
	rig.settings.damping = 0


static func rate(cues: Array, i: int) -> float:
	var a: Array = cues[i]
	var b: Array = cues[i + 1]
	return float(b[1] - a[1]) / (b[0] - a[0])


func station(t: float) -> float:
	return curve.sample(clampf(t, start, end))


func speed(t: float) -> float:
	var a := maxf(start, t - .05)
	var b := minf(end, t + .05)
	return (station(b) - station(a)) / (b - a)


func line_offset(s: float) -> float:
	# Framing offsets for the filmed approaches. Both looks use this
	# camera rail, independently of the measured positions in Replay.
	var lane := 0.
	if spec.venue == MONZA and s < 1000.:
		lane = -4.26 * (1. - smoothstep(788., 882., s)) * smoothstep(300., 737., s)
	elif spec.venue == MONZA:
		lane = 1.96 * smoothstep(3130., 3400., s) * (1. - smoothstep(3545., 3720., s))
	elif spec.venue == MONACO:
		lane = 2.12 * smoothstep(1096., 1170., s) * (1. - smoothstep(1182., 1205., s))
		lane += 1.28 * smoothstep(1490., 1610., s) * (1. - smoothstep(1780., 1870., s))
	elif spec.venue == SINGAPORE:
		lane = 1.62 * smoothstep(2790., 2878., s) * (1. - smoothstep(2908., 2940., s))
	return lane


func pose(road, s: float) -> Transform3D:
	var i := floori(s)
	var lane := line_offset(s)
	var body: Transform3D = road.at_station(i, lane).interpolate_with(
		road.at_station(i + 1, lane), s - i
	)
	# Follow the tangent of the offset rail, including the turn-in. Looking
	# straight down the centreline here makes a lateral move look like a slide.
	var left: Vector3 = road.at_station(i - 2, line_offset(i - 2)).origin
	var right: Vector3 = road.at_station(i + 2, line_offset(i + 2)).origin
	var turn := (line_offset(s + 2.) - line_offset(s - 2.)) / maxf(.1, left.distance_to(right))
	body.basis = body.basis * Basis(Vector3.UP, -atan(turn))
	return body


func frame(cam: Camera3D, body: Transform3D, kind: int, time: float, aspect: float):
	if kind != 0:
		rig.onboard = kind == 1
		rig.frame(cam, body, time, aspect, false)
		return
	var mount: Vector4 = MOUNTS[spec.venue]
	cam.fov = Rig.lens(mount.w, aspect)
	cam.near = .134
	cam.position = body * Vector3(mount.x, mount.y, 0.)
	var aim := body.basis.x - body.basis.y * tan(deg_to_rad(mount.z))
	cam.look_at(cam.position + aim * 20., body.basis.y)
