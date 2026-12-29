extends SceneTree
## Fixed-step tests for the drivetrain. No renderer, input device or network.
const Box = preload("res://drive/gearbox.gd")
const Car = preload("res://drive/car.gd")
const Venues = preload("res://venues.gd")
const Road = preload("res://replay/road.gd")
const Monza = preload("res://drive/monza.gd")
const STEP := Car.STEP
var checks := 0
var failures := 0


func check(ok: bool, label: String):
	checks += 1
	if not ok:
		push_error(label)
		failures += 1


func _initialize():
	automatic()
	assisted()
	shift_cues()
	manual()
	dynamics()
	print("Gearbox · %d checks · %d failures" % [checks, failures])
	quit(int(failures > 0))


func automatic():
	var b := Box.new()
	check(b.mode == Box.Mode.AUTOMATIC and b.gear == 1 and b.lights() == 0, "Default")
	check(not b.request(1, 0., 1.) and not b.notice, "Paddles in auto")
	for i in range(1, Box.TOP):
		b.tick(Box.LIMITS[i], 1., .1)
		check(b.gear == i and b.rpm == Box.REDLINE and b.lights() == 100, "Redline")
		b.tick(Box.LIMITS[i] + .1, 1., STEP)
		check(b.gear == i + 1 and b.shift_time > 0. and b.suggested() == 0, "Auto up")
		check(is_equal_approx(b.drive_factor(1.), .45), "Missing shift cut")
	for i in range(Box.TOP, 1, -1):
		b.tick(Box.LIMITS[i - 1] - 12., 0., .1)
		check(b.gear == i, "Shift oscillation")
		b.tick(Box.LIMITS[i - 1] - 12.1, 0., STEP)
		check(b.gear == i - 1 and b.shift_time > 0., "Auto down")
	check(not b.request(-1, 0., 0.), "Unexpected shift")


func assisted():
	var b := Box.new()
	b.select(Box.Mode.ASSISTED, 84.)
	check(b.request(1, 84., 1.), "Assisted early up")
	for i in 65:
		b.tick(84., 1., STEP)
	check(b.gear == 2 and not b.rejected, "Instant reversal of short shift")
	for i in 30:
		b.tick(84., 0., STEP)
	check(b.gear == 1 and b.notice.contains("Auto down"), "Missed assisted down")
	b.tick(105.2, 1., .2)
	check(b.gear == 2 and b.notice.contains("Auto up"), "Shift at limiter")
	b.tick(101., 0., .1)
	check(b.request(-1, 101., 0.) and b.gear == 1, "Allowed assisted downshift")
	b.tick(106., 1., .1)
	check(b.gear == 2, "Hold blocked rev protection")


func shift_cues():
	for mode in [Box.Mode.MANUAL, Box.Mode.ASSISTED]:
		for i in range(1, Box.TOP):
			var b := Box.new()
			var at_lights: float = Box.LIMITS[i] * Box.LIGHTS_FULL / Box.REDLINE + .01
			b.select(mode, at_lights)
			check(b.suggested() == i + 1 and b.lights() == 100, "Shift lights")
			b.request(1, at_lights, 1.)
			b.tick(at_lights - .5, .4, 1.)
			check(b.gear == i + 1 and not b.suggested(), "Opposite cues at constant speed")


func manual():
	var b := Box.new()
	b.select(Box.Mode.MANUAL, 0.)
	check(not b.request(-1, 0., 0.) and b.rejected, "First gear guard")
	for i in range(1, Box.TOP + 1):
		var limit: float = Box.LIMITS[i]
		b.tick(limit - .1, 1., .1)
		check(b.gear == i and not b.limited, "Premature shift")
		b.tick(limit, 1., STEP)
		check(b.gear == i and b.limited and b.drive_factor(1.) == 0., "Limiter")
		check(b.suggested() == (i + 1 if i < Box.TOP else 0), "Upshift cue")
		b.tick(limit + 4., 1., .3)
		check(b.gear == i and b.rpm == Box.REDLINE and b.lights() == 100, "Over-rev")
		b.tick(limit - .2, 1., STEP)
		check(b.limited, "Limiter chatter")
		b.tick(limit - 6., 1., STEP)
		check(not b.limited and b.drive_factor(1.) == 1., "Limiter release")
		if i < Box.TOP:
			check(b.request(1, limit, 1.) and b.gear == i + 1, "Upshift")
			check(b.rpm < Box.REDLINE and not b.limited, "Shift RPM")
			check(not b.request(1, limit, 1.) and not b.request(-1, limit, 0.), "Double tap")
	check(not b.request(1, 325., 1.) and b.rejected, "Top gear guard")
	for i in range(Box.TOP, 1, -1):
		var safe: float = Box.LIMITS[i - 1]
		b.tick(safe + .1, 0., .1)
		check(not b.request(-1, safe + .1, 0.) and b.rejected, "Over-rev downshift")
		b.tick(safe * .85, 0., 1.)
		check(b.gear == i and b.suggested() == i - 1 and not b.notice, "Queued rejected shift")
		check(b.request(-1, safe, 0.) and b.gear == i - 1, "Safe boundary")
		check(b.rpm == Box.REDLINE, "Downshift RPM")
	b.reset(283.)
	check(b.gear == 6 and b.mode == Box.Mode.MANUAL and not b.notice, "Rolling start")
	for i in 20:
		b.tick(48., 0., STEP, true)
	check(b.gear == 1 and b.guided and not b.suggested(), "Guided pit lane")
	b.tick(110., 1., .1)
	check(b.gear == 1 and b.limited and not b.guided, "Lost manual control at pit exit")


func dynamics():
	var survey := Venues.survey(Venues.MONZA)
	var path := PackedVector3Array()
	for q in survey.path:
		path.append(Vector3(q[0], q[1], q[2]))
	var car := Car.new(Monza.new(Road.new(path, survey.pit, survey)))
	var b := car.gearbox
	b.select(Box.Mode.MANUAL, 0.)
	car.speed = 75. / 3.6
	car.throttle = 1.
	car.update_engine()
	var low := car.acceleration(0.)
	var low_rpm := car.rpm
	car.throttle = 0.
	var braking := car.acceleration(0.)
	b.request(1, 75., 0.)
	for i in 10:
		car.update_engine()
	car.throttle = 1.
	check(car.acceleration(0.) < low and car.rpm < low_rpm and not car.shift_time, "Tall gear pull")
	car.throttle = 0.
	var coast := car.acceleration(0.)
	b.clutch = 1.
	check(braking < coast and coast < car.acceleration(0.), "Overrun and disengaged clutch")
	car.recover()
	check(car.gear == 1 and not b.clutch and car.rpm == Box.IDLE, "Recovery")
	check(b.mode == Box.Mode.MANUAL and not b.shift_time, "Recovery mode")
	car.assist.steering = 2
	car.assist.braking = 2
	var peak := 0.
	var cuts := 0
	for i in 5 * 120:
		car.advance(STEP, Vector3(0., 1., 0.))
		peak = maxf(peak, car.speed * 3.6)
		cuts += int(b.limited)
	check(cuts > 1 and peak > 105. and peak < 105.5 and car.gear == 1, "Real limiter")
	check(b.request(1, car.speed * 3.6, 1.), "Upshift out of limiter")
	for i in 60:
		car.advance(STEP, Vector3(0., 1., 0.))
	check(car.speed * 3.6 > peak + 10., "Missing drive after limiter")
