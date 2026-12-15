extends RefCounted
## Player car. A fixed-step bicycle model advances a free world-space
## position. Inputs are signed steering, accelerator and brake in that order.
const Monza = preload("res://drive/monza.gd")
const Lap = preload("res://drive/lap.gd")
const STEP := 1.0 / 120.
const GEARS := [0., 105., 143., 181., 217., 252., 284., 311., 348.]

var track: Monza
var lap := Lap.new()
var position: Vector2
var heading: float
var station: float
var lateral := 0.
var speed := 0.
var distance := 0.
var yaw := 0.
var curvature := 0.
var gear := 1
var rpm := 4100.
var throttle := 0.
var brake := 0.
var steer := 0.
var brake_seconds := .14
var running_time := 0.
var remainder := 0.
var outside := false
var wrong_way := false
var stopped := false
var shift_time := 0.


func _init(course: Monza):
	track = course
	restart()


func restart():
	lap = Lap.new()
	running_time = 0.
	spawn(Monza.APPROACH)


func grid_start(slot: Transform3D, index: int):
	lap = Lap.new()
	lap.start_grid()
	running_time = 0.
	spawn(index)
	position = Monza.flat(slot.origin)
	station = track.project(position, index)
	lateral = track.direction(index).cross(position - track.point(station))
	heading = Monza.flat(slot.basis.x).angle()


func recover():
	lap.invalidate()
	var checkpoint := track.recovery(station)
	if lap.standing and checkpoint == Monza.APPROACH:
		# The practice approach is on the previous lap, before the stripe.
		checkpoint = 0
	spawn(checkpoint)


func spawn(index: int):
	position = track.points[index]
	station = index
	lateral = 0.
	heading = track.direction(index).angle()
	if index == Monza.APPROACH:
		# Point along the straight instead of the slight bend on pit entry.
		heading = position.direction_to(track.points[330]).angle()
	wrong_way = false
	outside = false
	stopped = false
	distance = 0.
	yaw = 0.
	curvature = 0.
	speed = 0.
	gear = 1
	rpm = 4100.
	shift_time = 0.
	clear_inputs()


func clear_inputs():
	steer = 0.
	throttle = 0.
	brake = 0.
	remainder = 0.


func pose() -> Transform3D:
	return track.pose(position, Vector2.from_angle(heading), station)


func advance(delta: float, commands: Vector3, digital := false):
	# Ignore time spent loading or suspended. Normal frame rates consume
	# exactly the same ticks, including a sequence of 30, 60 and 120 Hz frames.
	remainder += clampf(delta, 0., .125)
	while remainder + 1.e-10 >= STEP and not stopped:
		remainder -= STEP
		tick(commands, digital)


func tick(commands: Vector3, digital: bool):
	var target := clampf(commands.x, -1., 1.)
	var rate := (3.15 if digital else 7.) if absf(target) > absf(steer) else 8.
	steer = move_toward(steer, target, rate * STEP)
	brake = move_toward(brake, clampf(commands.z, 0., 1.), STEP / brake_seconds)
	if brake > 0. or commands.z > 0.:
		throttle = 0.
	else:
		throttle = move_toward(throttle, clampf(commands.y, 0., 1.), 5.5 * STEP)

	var v2 := speed * speed
	var grip := 1.0 if not outside else .50
	var drive := minf(12.8 + .0024 * v2, 815. / maxf(1., speed))
	var drag := .33 + .00101 * v2 + (1. - throttle) * 1.15
	if outside:
		drag += 5. + .0028 * v2
	var deceleration := (17.8 + .0037 * v2) * brake
	var traction := drive * throttle * (.45 if shift_time > 0. else 1.)
	var acceleration := (traction - deceleration) * grip - drag
	var old_speed := speed
	speed = maxf(0., speed + acceleration * STEP)
	update_engine()

	# At speed the available lateral acceleration limits steering lock.
	# A car arriving too quickly can still overshoot the corner on full lock.
	var lateral_accel := (16.4 + .0053 * v2) * grip
	var maximum := minf(.131, lateral_accel / maxf(1., v2))
	var k := steer * maximum
	var travel := .5 * (speed + old_speed) * STEP
	var rotation := k * travel
	var slip := atan(1.83 * k)
	var velocity := Vector2.from_angle(heading + rotation * .5 + slip)
	var next_position := position + velocity * travel
	var next_station := track.project(next_position, station)
	var i := floori(next_station)
	var tangent := track.direction(i)
	var offset := tangent.cross(next_position - track.point(next_station))
	var axis := Vector2.from_angle(heading + rotation)
	if absf(offset) > track.limit(i, offset, axis):
		stopped = true
		speed = 0.
		lap.invalidate()
		clear_inputs()
		return
	position = next_position
	heading += rotation
	# Godot rotates the model's +X forward axis about +Y, opposite the
	# positive angle of our flat XZ coordinates.
	curvature = -k
	yaw -= rotation
	distance += travel
	running_time += STEP
	lateral = offset
	outside = absf(offset) > track.widths[i]
	wrong_way = tangent.dot(axis) < -.15
	if outside or wrong_way:
		lap.invalidate()
	lap.advance(station, next_station, track.length, STEP, tangent.dot(velocity) > 0.)
	if outside:
		lap.invalidate()
	station = next_station


func update_engine():
	var kmh := speed * 3.6
	shift_time = maxf(0., shift_time - STEP)
	if gear < 8 and kmh > GEARS[gear] and shift_time == 0.:
		gear += 1
		shift_time = .062
	elif gear > 1 and kmh < GEARS[gear - 1] - 12.:
		gear -= 1
		shift_time = .042
	rpm = maxf(4100. + 2700. * throttle, 12300. * kmh / GEARS[gear])


func braking_distance(target_kmh: float) -> float:
	# Early, advisory brake marker. Include reaction and brake ramp time.
	var target := target_kmh / 3.6
	if speed <= target:
		return 0.
	var mean_decel := 18. + .002 * (speed * speed + target * target)
	return (
		(speed * speed - target * target) / (2. * mean_decel) + speed * (.45 + brake_seconds * .5)
	)
