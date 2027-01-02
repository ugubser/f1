extends RefCounted
## Optional driver aids. These can only ask for steering, reduce the lever
## request or apply the brake. All three modes use the same tyre forces.
const Track = preload("res://drive/track.gd")
const STEERING := ["Off", "Stability", "Guided"]
const BRAKING := ["Off", "Light", "Early"]
const LIGHT_SCALE := 1.25
var steering := 0
var braking := 0
var brake_request := 0.
var limiting := false
var offset := 0.
var track: Track
var pace := PackedFloat32Array()
var apex_speed := {}


func _init(course: Track):
	track = course
	pace.resize(track.length)
	# Design a speed envelope from the survey. Reserve some lateral grip
	# for the player's chosen line, especially through the two chicanes.
	for i in track.length:
		var a := track.direction(posmod(i - 6, track.length))
		var b := track.direction((i + 6) % track.length)
		var bend := absf(a.angle_to(b)) / 12.
		pace[i] = minf(97., sqrt(12.4 / maxf(.001, bend - .0033)))
	# Limit the approach to each bend by available stopping distance, then
	# smooth the exit. Two passes also cover a bend near the timing line.
	for j in 2 * track.length:
		var i := track.length - 1 - j % track.length
		var v := pace[(i + 1) % track.length]
		var decel := 12. + .00225 * v * v
		pace[i] = minf(pace[i], sqrt(v * v + 2. * decel))
	for j in 2 * track.length:
		var i := j % track.length
		var v := pace[posmod(i - 1, track.length)]
		pace[i] = minf(pace[i], sqrt(v * v + 16.))
	# Show the slowest planned speed at and just after the marker.
	# A turn can run through the timing line.
	for turn in track.turns:
		var slowest := 97.
		for i in range(turn[0], turn[0] + 46):
			slowest = minf(slowest, pace[i % track.length])
		apex_speed[turn[0]] = slowest


func advice(turn: Array) -> int:
	if braking == 0 and track.id == Track.Venues.MONZA:
		return turn[3]
	var scale := LIGHT_SCALE if braking == 1 else 1.
	return 5 * roundi(apex_speed[turn[0]] * scale * 3.6 / 5.)


func reset(lateral: float):
	offset = lateral
	brake_request = 0.
	limiting = false


func speed_at(s: float) -> float:
	var i := floori(s)
	return lerpf(pace[posmod(i, track.length)], pace[posmod(i + 1, track.length)], s - i)


func adjust(car, input: Vector3, max_curve: float, dt: float) -> Vector3:
	brake_request = 0.
	limiting = false
	if car.wrong_way or (steering == 0 and braking == 0):
		return input
	var command := input
	if steering:
		command.x = turn(car, input.x, max_curve, dt)
	if braking:
		# Preview includes the brake response and tyre load transfer. Never
		# raise the throttle, even if the player lifts in a braking zone.
		var speed: float = car.speed
		var s: float = car.station
		var ahead := clampf(speed * .26, 4., 25.)
		var target := minf(speed_at(s), speed_at(s + ahead))
		if braking == 1:
			target *= LIGHT_SCALE
		# A worn set requires a lower corner speed and an earlier brake.
		target *= sqrt(car.tyres.condition) * car.tune.speed_scale(target, car.wake)
		var error := speed - target
		var power := 1. - smoothstep(-2.6, 0., error)
		# A rapid change of line in a chicane can demand all the grip
		# just as the brake releases. Keep some in reserve until the
		# driver and car are pointing into the same bend again.
		if steering == 2:
			var lock := smoothstep(.70, 1., absf(command.x))
			var missed_line := smoothstep(.85, 2., absf(car.lateral - offset))
			power *= 1. - .85 * lock * missed_line
		limiting = power < .98 and command.y > 0.
		command.y *= power
		brake_request = smoothstep(-.2, 2.6, error)
		command.z = maxf(input.z, brake_request)
	return command


func turn(car, stick: float, max_curve: float, dt: float) -> float:
	var speed: float = car.speed
	var s: float = car.station
	var forward := Vector2.from_angle(car.heading)
	var look := clampf(speed * (.45 if braking == 1 else .36), 7.2, 30.)
	var tangent := track.direction(int(s + look) % track.length)
	if steering == 1:
		# Damp heading error when the grip springs back. Keep direct manual
		# steering through the bends and give extra room near the verges.
		var axis := track.direction(int(s))
		var error := forward.angle_to(axis)
		var edge := track.surface.edge(int(s), car.lateral) - .6
		if track.surface.street:
			edge = minf(edge, track.lanes[int(s)][int(car.lateral > 0.)] + .25)
		var out := smoothstep(minf(2.4, edge * .7), edge, absf(car.lateral))
		var trim := error * minf(4., speed * .12) - signf(car.lateral) * out * .32
		return clampf(stick + clampf(trim, -.38, .38) * (1. - absf(stick)), -1., 1.)
	# Guided steering treats sideways travel as the desired line through
	# a turn. Slew the aim point so a short twist cannot flick the car.
	var room := minf(4.2, track.surface.edge(int(s), stick) - 2.1)
	var light := braking == 1
	room *= lerpf(.36 if light else .48, 1., smoothstep(15., 52., speed_at(s)))
	var rate := 1. + speed * .085 if light else 1.8 + speed * .10
	var target := stick * room
	if track.surface.street:
		var band := track.lanes[int(s + look) % track.length]
		# The pursuit point is ahead of the driver's rear axle. Reserve
		# space for the tail as the pit wall closes in.
		var room_now := track.lanes[int(s)]
		band = band.min(room_now)
		var extra := .46 * smoothstep(35., 63., speed)
		target = clampf(target, -band.x + extra, band.y - extra)
	offset = move_toward(offset, target, dt * minf(6., rate))
	var ahead := track.point(s + look) + Vector2(-tangent.y, tangent.x) * offset
	var aim: Vector2 = ahead - car.position
	var curve := 2. * forward.cross(aim) / maxf(1., aim.length_squared())
	return clampf(curve / max_curve, -1., 1.)
