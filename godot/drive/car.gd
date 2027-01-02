extends RefCounted
## Player car. A fixed-step bicycle model advances a free world-space
## position. Inputs are signed steering, accelerator and brake in that order.
const Track = preload("res://drive/track.gd")
const Lap = preload("res://drive/lap.gd")
const Trace = preload("res://drive/lap_trace.gd")
const CornerPractice = preload("res://drive/corner_practice.gd")
const Assistance = preload("res://drive/assistance.gd")
const Tyres = preload("res://drive/tyres.gd")
const Stint = preload("res://drive/racing/stint.gd")
const Gearbox = preload("res://drive/gearbox.gd")
const STEP := 1.0 / 120.
const FULL_LIMIT_BRAKE := 1.8  # m/s above the requested speed

var track: Track
var lap: Lap
var trace: Trace
var assist: Assistance
var tyres := Tyres.new()
var tune: Tyres.CarSpec:
	get:
		return tyres.tune
	set(value):
		tyres.tune = value
# A telemetry estimate for the player's Medium set in practice and time
# trials. Its grip never enters the integrator or recorded comparisons.
var practice_set: Stint
var crashed := false
var impact_time := 0.
# Strongest new contact across the physics steps in one Drive update.
# Zero is a glancing touch. A negative value means no new contact.
var impact_speed := -1.
var manual_brake := false
var pending_brake := 0.
var returning_power := false
var return_seconds := .65
var position: Vector2
var heading: float
var station: float
var lateral := 0.
var speed := 0.
var distance := 0.
var yaw := 0.
var curvature := 0.
var gearbox := Gearbox.new()
var gear: int:
	get:
		return gearbox.gear
	set(value):
		gearbox.gear = value
var rpm: float:
	get:
		return gearbox.rpm
var throttle := 0.
var brake := 0.
var steer := 0.
var brake_seconds := .14
var running_time := 0.
var remainder := 0.
var outside := false
var wrong_way := false
var stopped := false
var shift_time: float:
	get:
		return gearbox.shift_time
var speed_cap := INF
var flag_cap := INF
var wake := 0.


func _init(course: Track):
	track = course
	assist = Assistance.new(track)
	restart()


func monitor_practice():
	practice_set = Stint.new(track.length, track.full_laps, "MEDIUM", track.full_laps)


func restart():
	if practice_set:
		practice_set.fit("MEDIUM", true)
	lap = Lap.new(track.gates, track.sectors)
	running_time = 0.
	spawn(track.approach)


func grid_start(slot: Transform3D, index: int):
	practice_set = null
	lap = Lap.new(track.gates, track.sectors)
	running_time = 0.
	spawn(index)
	position = Track.flat(slot.origin)
	station = track.project(position, index)
	lap.start_grid(track.grid_progress(station) < 0.)
	lateral = track.direction(index).cross(position - track.point(station))
	heading = Track.flat(slot.basis.x).angle()
	assist.reset(lateral)


func pit_start(at: float, position_on_lane: Vector2, axis: Vector2, offset: float):
	# The Montréal queue waits just before the timing stripe. The first
	# crossing starts lap one, as for a grid box behind the line.
	var before_stripe := track.grid_progress(at) < 0.
	assert(at >= 0. and (at < track.gates[0] or (before_stripe and at >= track.pit_in)))
	practice_set = null
	lap = Lap.new(track.gates, track.sectors)
	running_time = 0.
	spawn(int(at))
	position = position_on_lane
	station = at
	lateral = offset
	heading = axis.angle()
	lap.start_grid(before_stripe)
	tyres.pit_surface()


func flying_start():
	rolling_start(track.approach, track.rolling_kmh)


func rolling_start(at: int, kmh: float):
	if practice_set:
		practice_set.fit("MEDIUM", true)
	lap = Lap.new(track.gates, track.sectors)
	running_time = 0.
	spawn(at)
	speed = kmh / 3.6
	gearbox.reset(kmh)


func recover():
	lap.invalidate()
	var checkpoint := track.recovery(station)
	if lap.standing and not lap.opening and checkpoint == track.approach:
		# The practice approach is on the previous lap, before the stripe.
		checkpoint = 0
	if checkpoint < track.approach:
		lap.opening = false
	spawn(checkpoint)


func spawn(index: int):
	speed_cap = INF
	flag_cap = INF
	wake = 0.
	tyres.condition = 1.
	tyres.water_drag = 0.
	tyres.aquaplaning = 0.
	tyres.drainage = 0.
	position = track.points[index]
	station = index
	lateral = 0.
	heading = track.spawn_axis(index).angle()
	wrong_way = false
	outside = false
	stopped = false
	crashed = false
	impact_time = 0.
	impact_speed = -1.
	assist.reset(0.)
	tyres.reset()
	tyres.sample(track, station, position, Vector2.from_angle(heading), lateral)
	distance = 0.
	yaw = 0.
	curvature = 0.
	speed = 0.
	gearbox.reset()
	clear_inputs()


func clear_inputs():
	gearbox.clear()
	manual_brake = false
	pending_brake = 0.
	returning_power = false
	steer = 0.
	throttle = 0.
	brake = 0.
	remainder = 0.


func pose() -> Transform3D:
	return track.pose(position, Vector2.from_angle(heading), station)


func advance(
	delta: float,
	commands: Vector3,
	digital := false,
	practice: CornerPractice = null,
	lane_tick := Callable()
):
	if practice and practice.finished:
		return
	# Ignore time spent loading or suspended. Normal frame rates consume
	# exactly the same ticks, including a sequence of 30, 60 and 120 Hz frames.
	remainder += clampf(delta, 0., .125)
	# A display can run faster than 120 Hz. Cut the power on the input
	# frame and keep even a one-frame tap until the next physics step.
	if commands.z > 0. and remainder + 1.e-10 < STEP and not stopped and delta > 0.:
		pending_brake = maxf(pending_brake, commands.z)
		manual_brake = true
		throttle = 0.
		returning_power = true
	while remainder + 1.e-10 >= STEP and not stopped:
		remainder -= STEP
		var before := station
		var input := commands
		input.z = maxf(input.z, pending_brake)
		pending_brake = 0.
		if lane_tick.is_valid():
			# The surveyed service lane shares the frame accumulator, brake
			# latch and clock. It supplies a different path for this tick.
			lane_tick.call(input)
		else:
			tick(input, digital)
		if practice and practice.observe(self, before, STEP):
			break


func update_pedals(input: Vector3, command: Vector3):
	manual_brake = input.z > 0.
	var response := brake_seconds if manual_brake else minf(.14, brake_seconds)
	var requested := move_toward(brake, clampf(command.z, 0., 1.), STEP / response)
	# A slow button ramp must never weaken automatic corner braking.
	brake = maxf(requested, minf(assist.brake_request, brake + STEP / .14))
	if brake > 0. or command.z > 0.:
		# The lever can stay advanced while button 6 controls the brakes.
		# Never queue a fixed power level. Re-read the lever on release.
		throttle = 0.
		returning_power = true
		return
	var request := clampf(command.y, 0., 1.)
	if returning_power:
		# Ease torque in on the exit. A lift, even mid-ramp, takes effect
		# immediately. Full power is only possible at full lever travel.
		var load := absf(tyres.use_lat)
		var rate := lerpf(1., .28, smoothstep(.5, 1., load)) / return_seconds
		throttle = minf(request, throttle + rate * STEP)
		if input.y <= 0. or (throttle >= request and not assist.limiting):
			returning_power = false
	else:
		throttle = minf(request, throttle + 5.5 * STEP)


func acceleration(k: float) -> float:
	var v2 := speed * speed
	var drive := minf(12.8 + .0024 * v2, 815. / maxf(1., speed))
	var ratio := gearbox.coupling(speed * 3.6)
	var drag := Tyres.drag(v2, throttle, gearbox.engine_braking(ratio), tune.aero(wake))
	var traction := drive * throttle * gearbox.drive_factor(ratio) * tune.power
	return tyres.forces(speed, k, traction, brake, STEP) - drag


func tick(commands: Vector3, digital: bool):
	var v2 := speed * speed
	var max_curve := minf(.131, Tyres.steering_limit(v2) * tune.corner)
	var command := assist.adjust(self, commands, max_curve, STEP)
	var cap := minf(speed_cap, flag_cap)
	if cap < INF:
		var excess := speed - cap
		var demand := smoothstep(-.15, FULL_LIMIT_BRAKE, excess)
		# A flag can arrive at the apex. Leave enough grip to stay on the
		# road even when the whole field must slow to a stop for a red.
		# The pit limiter, an obstacle and the driver's brake take priority.
		if track.surface.street and demand > 0. and is_inf(speed_cap):
			demand = minf(demand, tyres.corner_brake(v2, command.x * max_curve))
		assist.brake_request = maxf(assist.brake_request, demand)
		command.z = maxf(command.z, assist.brake_request)
		command.y *= 1. - smoothstep(-1.3, 0., excess)
		assist.limiting = assist.limiting or command.y < commands.y
	var target := clampf(command.x, -1., 1.)
	var rate := 3.15 if digital and assist.steering != 2 else 7.
	if absf(target) < absf(steer):
		rate = 8.
	steer = move_toward(steer, target, rate * STEP)
	update_pedals(commands, command)
	var k := steer * max_curve
	var accel := acceleration(k)
	var old_speed := speed
	speed = maxf(0., speed + accel * STEP)
	update_engine()
	var travel := .5 * (speed + old_speed) * STEP
	var rotation := tyres.yaw_rate * STEP if travel > 0. else 0.
	var slip := atan(1.83 * k) - tyres.rear_slip
	var velocity := Vector2.from_angle(heading + rotation * .5 + slip)
	var next_position := position + velocity * travel
	var next_station := track.project(next_position, station)
	var tangent := track.direction(int(next_station))
	var offset := tangent.cross(next_position - track.point(next_station))
	var axis := Vector2.from_angle(heading + rotation)
	impact_time = maxf(0., impact_time - STEP)
	var hit := track.contact(next_position, axis, next_station, offset)
	if hit.z > 0.:
		var normal := Vector2(hit.x, hit.y)
		var inward := maxf(0., velocity.dot(normal))
		lap.invalidate()
		var hard := speed * inward >= 8.5 or hit.z > 1.
		if impact_time <= 0. or hard:
			impact_speed = maxf(impact_speed, speed * inward)
		impact_time = .55
		if hard:
			halt(true)
			return
		# Remove the component into the wall and lose speed to scraping.
		# Separate the car slightly to prevent a second impulse at rest.
		next_position -= normal * (hit.z + .035)
		axis = (axis - normal * (maxf(0., axis.dot(normal)) + .025)).normalized()
		if axis.is_zero_approx():
			halt(true)
			return
		speed *= clampf(1. - .08 - inward * .42, .38, .92)
		tyres.reset()
		steer = 0.
		next_station = track.project(next_position, station)
		tangent = track.direction(int(next_station))
		offset = tangent.cross(next_position - track.point(next_station))
	if track.out_of_bounds(int(next_station), offset):
		halt(false)
		return
	position = next_position
	heading = axis.angle()
	curvature = -k
	yaw -= rotation
	distance += travel
	running_time += STEP
	if practice_set:
		practice_set.observe(STEP, travel, speed, tyres)
	lateral = offset
	tyres.sample(track, next_station, position, axis, lateral)
	outside = tyres.outside
	wrong_way = tangent.dot(axis) < -.15
	var invalid := outside or wrong_way or hit.z > 0.
	if invalid:
		lap.invalidate()
	lap.advance(station, next_station, track.length, STEP, tangent.dot(velocity) > 0.)
	if invalid:
		lap.invalidate()
	station = next_station
	if trace:
		trace.record(self)


func halt(wall: bool):
	stopped = true
	crashed = wall
	speed = 0.
	lap.invalidate()
	clear_inputs()


func update_engine(guided_lane := false):
	gearbox.tick(speed * 3.6, throttle, STEP, guided_lane)


func braking_distance(target_kmh: float) -> float:
	# Allow time for reaction and pressure rise. High-speed entries need
	# more margin to share grip between braking and turning.
	var target := target_kmh / 3.6
	if speed <= target:
		return 0.
	var mean_decel := (
		(18. + .002 * (speed * speed + target * target)) * tyres.condition * tune.braking
	)
	var reaction := lerpf(.34, .475, smoothstep(62., 82., target_kmh))
	var metres := (speed * speed - target * target) / (2. * mean_decel)
	if tyres.water_drag > 0.:
		metres = tyres.wet_stopping(speed, target)
	return metres + speed * (reaction + brake_seconds * .5)
