extends SceneTree
## Monza handling, assists and brake interlock. Inputs follow the same
## 120 Hz path that the driver uses. Fixed poses only set up contact cases.
const Venues = preload("res://venues.gd")
const Road = preload("res://replay/road.gd")
const Monza = preload("res://drive/monza.gd")
const Surface = preload("res://drive/surface.gd")
const Car = preload("res://drive/car.gd")
const Tyres = preload("res://drive/tyres.gd")
const Controls = preload("res://drive/controls.gd")
var track: Monza
var car: Car
var failures := 0
var checks := 0


func check(ok: bool, why: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(why)


func _initialize():
	var survey := Venues.survey(Venues.MONZA)
	var path := PackedVector3Array()
	for q in survey.path:
		path.append(Vector3(q[0], q[1], q[2]))
	track = Monza.new(Road.new(path, survey.pit, survey))
	car = Car.new(track)
	check_pedals()
	check_grip()
	check_surfaces()
	check_barriers()
	check_aids()
	if "--extended" in OS.get_cmdline_user_args():
		check_matrix()
	if "--stress" in OS.get_cmdline_user_args():
		for batch in 8:
			check_random_laps(batch)
	print("Handling • ", checks, " checks • ", failures, " failures")
	quit(int(failures > 0))


func check_pedals():
	var c := Controls.new("")
	c.device = 8
	c.identity = "test"
	c.copilot = true
	# The real device selected at startup may be a wheel. This fixture
	# needs the Mac Copilot lever and button brake, regardless of USB input.
	c.choose_profile(Controls.Bindings.LEVER)
	var times := []
	for setting in Controls.RETURNS:
		car.flying_start()
		car.return_seconds = setting
		c.axes[3] = -1.
		c.apply_buttons(false, false)
		for i in 60:
			car.advance(Car.STEP, c.value)
		check(car.throttle == 1., "No power on straight")
		c.apply_buttons(true, false)
		car.advance(Car.STEP, c.value)
		check(
			car.throttle == 0. and car.brake > 0. and car.manual_brake,
			"Brake did not cut in one tick"
		)
		for i in 60:
			car.advance(Car.STEP, c.value)
		check(car.throttle == 0. and car.brake == 1. and c.lever_demand == 1., "Lever fought brake")
		c.apply_buttons(false, false)
		var safe := true
		var first := -1
		for i in 240:
			var before := car.throttle
			car.advance(Car.STEP, c.value)
			if car.throttle > 0. and first < 0:
				first = i
			safe = safe and (car.brake == 0. or car.throttle == 0.) and car.throttle >= before
			if car.throttle == 1.:
				times.append((i + 1 - first) * Car.STEP)
				break
		check(safe and first > 0 and car.throttle == 1., "Incomplete or overlapping return")
		check(not times.is_empty() and absf(times[-1] - setting) < .01, "Return duration")
	check(
		times.size() == 3 and times[0] > times[1] and times[1] > times[2], "Return setting ignored"
	)
	car.return_seconds = .65
	c.apply_buttons(true, false)
	car.advance(.1, c.value)
	c.axes[3] = -.0351
	c.apply_buttons(false, false)
	for i in 12:
		car.advance(.075, c.value)
		check(car.throttle <= c.lever_demand, "Restored previous throttle after lever reduction")
	check(car.throttle > .4 and car.throttle < .45, "Did not return to selected power")
	c.apply_buttons(true, false)
	car.advance(.1, c.value)
	c.axes[3] = .6627
	c.apply_buttons(false, false)
	for i in 10:
		car.advance(.1, c.value)
	check(car.throttle == 0. and not car.returning_power, "Idle restored stale power")
	c.axes[3] = -1.
	c.apply_buttons(false, false)
	car.advance(.1, c.value)
	c.apply_buttons(true, false)
	car.advance(.1, c.value)
	c.apply_buttons(false, false)
	car.advance(.125, c.value)
	check(car.returning_power and car.throttle > 0., "No power after tap")
	c.apply_buttons(false, true)
	car.advance(Car.STEP, c.value)
	check(car.throttle == 0. and not car.returning_power, "Reverse did not cancel the ramp")
	# Auto braking can still be reducing the request when the driver releases.
	car.returning_power = true
	car.assist.limiting = true
	car.update_pedals(Vector3(0, 1, 0), Vector3.ZERO)
	check(car.returning_power and car.throttle == 0., "Forgot power return while limited")
	car.assist.limiting = false
	car.tyres.use_lat = 1.
	car.update_pedals(Vector3(0, 1, 0), Vector3(0, 1, 0))
	check(
		car.throttle > 0. and car.throttle < .5 * Car.STEP / car.return_seconds,
		"Excess torque on exit"
	)
	car.clear_inputs()
	check(car.throttle == 0. and car.brake == 0. and not car.returning_power, "Pause input leak")
	print("Power return after pressure release • ", times, " s")


func check_grip():
	var tyre := Tyres.new()
	var speed := 48.
	var limit := Tyres.steering_limit(speed * speed)
	var hard := tyre.forces(speed, limit, 0., 1., Car.STEP)
	check(hard < -20. and tyre.understeer > .4 and tyre.use_lat < .6, "No front saturation")
	var straight := tyre.forces(speed, 0., 0., 1., Car.STEP)
	check(straight < hard, "Steering did not reduce braking grip")
	var fast := tyre.forces(85., 0., 0., 1., Car.STEP)
	check(fast < straight - 12., "No speed-dependent brake grip")
	tyre.forces(speed, limit, 0., 0., Car.STEP)
	check(tyre.use_lat > .99 and tyre.understeer == 0., "Missing steady-state cornering grip")
	tyre.grip = .56
	for i in 40:
		tyre.forces(35., .018, 15., 0., Car.STEP)
	check(tyre.rear_slip > .04 and tyre.yaw_rate > .2, "No rear breakaway under power")
	for i in 110:
		tyre.forces(35., 0., 0., 0., Car.STEP)
	check(absf(tyre.rear_slip) < .001 and absf(tyre.yaw_rate) < .001, "Slip did not settle")
	var worst := 0.
	for grip in Surface.GRIP:
		tyre.grip = grip
		for v in range(0, 103, 3):
			for steer in [-1., -.6, .3, 1.]:
				for pedal in [-1., -.5, 0., .5, 1.]:
					var curve: float = steer * Tyres.steering_limit(v * v)
					tyre.forces(v, curve, maxf(pedal, 0.) * 17., maxf(-pedal, 0.), Car.STEP)
					worst = maxf(worst, Vector2(tyre.use_lat, tyre.use_long).length())
	check(worst <= 1.00001 and worst > .99, "Combined forces do not respect grip ellipse")


func place(i: int, lateral: float):
	car.restart()
	car.spawn(i)
	var axis := track.direction(i)
	car.lateral = lateral
	car.position += Vector2(-axis.y, axis.x) * lateral
	car.lap.number = 1
	car.lap.valid = true
	car.tyres.sample(track, i, car.position, axis, lateral)


func check_surfaces():
	var edge := track.widths[2510]
	place(2510, 0.)
	var asphalt := car.pose()
	check(car.tyres.grip == 1. and car.tyres.kind == Surface.Kind.ROAD, "Road contact")
	place(2510, edge)
	var kerb := car.pose()
	check(car.tyres.on_kerb and not car.tyres.outside and car.tyres.grip > .9, "Legal Lesmo kerb")
	check(kerb.origin.y > asphalt.origin.y + .009 and kerb.basis.z.y > .015, "Kerb height and roll")
	place(2510, -edge - 4.8)
	check(car.tyres.kind == Surface.Kind.GRAVEL and car.tyres.grip < .45, "Lesmo runoff")
	var gravel := car.tyres.forces(35., 0., 0., 0., Car.STEP)
	check(gravel < -8. and car.tyres.outside, "Gravel has no rolling resistance")
	place(1885, track.widths[1885] + 1.35)
	check(car.tyres.kind == Surface.Kind.GRASS and car.tyres.outside, "Missing grass")
	place(3891, -track.widths[3891])
	check(car.tyres.on_kerb and not car.tyres.outside, "Legal Ascari kerb")
	place(3891, track.widths[3891] + 1.35)
	check(car.tyres.kind == Surface.Kind.APRON and car.tyres.outside, "Ascari cut")
	car.speed = 25.
	car.advance(Car.STEP, Vector3.ZERO)
	check(not car.lap.valid and not car.stopped, "Paved excursion should cost lap, not stop car")
	place(3950, track.widths[3950] + 4.8)
	check(car.tyres.kind == Surface.Kind.GRAVEL and car.tyres.resistance > 8., "Ascari gravel")
	place(5605, track.widths[5605] + 3.1)
	car.advance(Car.STEP, Vector3.ZERO)
	check(car.stopped and not car.crashed and not car.lap.valid, "Open pit approach")
	var misses := 0
	var samples := 0
	for i in track.length:
		var axis := track.direction(i)
		for side in [-1., 1.]:
			var offset: float = side * (track.widths[i] - 1.24)
			var pos := track.points[i] + Vector2(-axis.y, axis.x) * offset
			car.tyres.sample(track, i, pos, axis, offset)
			if car.tyres.outside or track.contact(pos, axis, i, offset).z > 0.:
				misses += 1
			samples += 1
	check(not misses, "Unexpected legal-strip contacts: %d of %d" % [misses, samples])


func check_barriers():
	for side in [-1., 1.]:
		var wall := track.surface.barrier(78, side > 0.)
		for angle in [.06, .37]:
			place(78, (wall - 2.25) * side)
			car.heading += side * angle
			car.speed = 50.
			var contacts := 0
			var pulses := 0
			for i in 100:
				car.impact_speed = -1.
				car.advance(Car.STEP, Vector3.ZERO)
				if car.impact_speed >= 0.:
					pulses += 1
					check((car.impact_speed >= 8.5) == (angle > .1), "Wrong barrier pulse strength")
				if car.impact_time >= .549:
					contacts += 1
				if car.stopped:
					break
			check(contacts == 1 and not car.lap.valid, "Wall did not register exactly one hit")
			check(pulses == 1, "One pulse per wall contact")
			if angle < .1:
				var axis := Vector2.from_angle(car.heading)
				check(not car.stopped and car.speed > 25. and car.speed < 45., "No glancing loss")
				check(
					track.contact(car.position, axis, car.station, car.lateral).z == 0.,
					"Still intersecting wall"
				)
				check(car.station > 110., "Scraping stopped the car")
			else:
				check(
					car.stopped and car.crashed and car.speed == 0.,
					"Hard impact drove through wall"
				)
				car.recover()
				check(
					not car.crashed and not car.stopped and not car.lap.valid,
					"Failed barrier recovery"
				)


func check_aids():
	place(500, 0.)
	car.speed = 76.
	car.heading += .05
	var full := Vector3(0., 1., 0.)
	var limit := Tyres.steering_limit(car.speed * car.speed)
	car.assist.steering = 1
	var trim := car.assist.adjust(car, full, limit, Car.STEP)
	check(trim.x < 0. and trim.x >= -.38 and trim.y == 1., "No stability trim")
	var steer := Vector3(1., .6, 0.)
	check(car.assist.adjust(car, steer, limit, Car.STEP) == steer, "Stability overruled lock")
	car.assist.steering = 0
	car.assist.braking = 2
	place(805, 0.)
	car.speed = 75.
	var command := car.assist.adjust(car, steer, limit, Car.STEP)
	check(command.x == steer.x and command.z == 1. and command.y == 0., "Late Rettifilo braking")
	car.brake_seconds = .32
	car.update_pedals(Vector3(0, 0, 1), Vector3(0, 0, 1))
	check(car.brake >= Car.STEP / .14, "Button softened automatic braking")
	car.brake_seconds = .14
	place(420, 0.)
	car.speed = 39.
	check(
		car.assist.adjust(car, Vector3.ZERO, limit, Car.STEP) == Vector3.ZERO, "Automatic throttle"
	)
	car.assist.steering = 2
	for mode in [2, 1]:
		car.assist.braking = mode
		for line in ["centre", "left", "right", "weave", "pedals"]:
			var seconds := drive_lap(line, 60)
			check(
				(
					(seconds > 96. and seconds < 110.)
					if mode == 2
					else (seconds > 84. and seconds < 94.)
				),
				"Unreasonable assisted lap"
			)
			print("Assisted ", mode, " / ", line, " • %.3f s" % seconds)


func drive_lap(line: String, hz: int) -> float:
	car.flying_start()
	var safe := true
	var peak := 0.
	var cut := false
	var steer := false
	var peak_speed := 0.
	var first := 0.
	for i in 160 * hz:
		var t := float(i) / hz
		var input := Vector3(0, 1, 0)
		match line:
			"left":
				input.x = -1.
			"right":
				input.x = 1.
			"weave":
				input.x = sin(t * 1.56) * .76
			"pedals":
				input.x = .66 * sin(t * 1.33)
				if (
					(car.station > 680 and car.station < 755)
					or (car.station > 3570 and car.station < 3640)
				):
					input.z = 1.
					input.y = 0.
		var previous := car.position
		car.advance(1. / hz, input)
		safe = safe and previous.distance_to(car.position) < 102. * (1. / hz + Car.STEP)
		safe = safe and not (car.throttle > 0. and car.brake > 0.) and car.throttle <= 1.
		peak = maxf(peak, absf(car.lateral))
		peak_speed = maxf(peak_speed, car.speed)
		steer = steer or absf(car.steer) > .5
		if car.station > 650. and car.station < 850. and car.assist.brake_request > .2:
			cut = cut or (car.throttle == 0. and car.brake > .01)
		if car.station > 874. and car.station < 880.:
			first = car.speed
		if car.stopped or car.lap.number > 1:
			break
	var run := (
		"%s / %d Hz / %d / %.2f / %.2f"
		% [line, hz, car.assist.braking, car.brake_seconds, car.return_seconds]
	)
	check(safe and cut and steer and peak_speed > 80., "Assistance missing " + run)
	# Early carries roughly 72 km/h into the turn, Light about 89.
	var target := 20. if car.assist.braking == 2 else 24.6
	check(absf(first - target) < 1.5, "Wrong Rettifilo entry speed " + run)
	check(
		not car.stopped and car.lap.last_valid and car.lap.completed == 1,
		"Guided lap failed " + run
	)
	if line == "centre":
		check(peak < 1.15, "Excess drift " + run)
	else:
		check(peak > 2. and peak < 5.2, "Steering travel " + run)
	return car.lap.last_time


func check_matrix():
	for ramp in Controls.PRESSURES:
		for power in Controls.RETURNS:
			car.brake_seconds = ramp
			car.return_seconds = power
			for mode in [1, 2]:
				car.assist.braking = mode
				var t := drive_lap("centre", 30)
				check(absf(t - drive_lap("centre", 144)) < .0001, "Frame-dependent lap time")
				drive_lap("pedals", 30)
				drive_lap("weave", 76)


func check_random_laps(batch: int):
	# Reproduce hard changes of direction and re-application of full power
	# between the two halves of a chicane. Use an independent seed each lap.
	var rng := RandomNumberGenerator.new()
	var worst := 0.
	car.assist.steering = 2
	car.assist.braking = 2 if batch == 7 else 1
	for j in 120:
		var seed_value := 4983859 + 120 * batch + j
		rng.seed = seed_value
		car.flying_start()
		car.brake_seconds = Controls.PRESSURES[j % 4]
		car.return_seconds = Controls.RETURNS[2 if batch < 5 else 2 - j % 3]
		var target := 0.
		var change := 0.
		var release := 0.
		var pedal := 0.
		var t := 0.
		while car.lap.number < 2 and not car.stopped and t < 190.:
			var dt := rng.randf_range(.006, .050)
			t += dt
			if t > change:
				change = t + rng.randf_range(.09, 1.9)
				target = rng.randf_range(-1., 1.)
				if j % 2:
					target = signf(target)
				pedal = 1. if rng.randf() > .25 else rng.randf_range(.14, 1.)
				if rng.randf() < .10:
					release = t + rng.randf_range(.05, .5)
			var input := Vector3(target, 0. if t < release else pedal, float(t < release))
			car.advance(dt, input, j % 2 == 1)
			worst = maxf(worst, absf(car.lateral))
			if car.lap.number and not car.lap.valid:
				break
		check(
			car.lap.last_valid and not car.stopped,
			"Seed %d failed at %.1f" % [seed_value, car.station]
		)
	print("Stress %d / 8 • 120 laps • maximum offset %.2f m" % [batch + 1, worst])
