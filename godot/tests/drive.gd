extends SceneTree
## A test-only driver uses the same three inputs as a human with the
## steering and brake aids off. No pose, speed or lap is injected on the run.
const Venues = preload("res://venues.gd")
const Road = preload("res://replay/road.gd")
const Monza = preload("res://drive/monza.gd")
const Car = preload("res://drive/car.gd")
const Lap = preload("res://drive/lap.gd")
var failures := 0
var track: Monza
var pilot = load(get_script().resource_path.get_base_dir().path_join("pilot.gd"))


func check(ok: bool, message: String):
	if not ok:
		push_error(message)
		failures += 1


func _initialize():
	if "--film" in OS.get_cmdline_user_args():
		film.call_deferred()
		return
	var survey := Venues.survey(Venues.MONZA)
	var path := PackedVector3Array()
	for q in survey.path:
		path.append(Vector3(q[0], q[1], q[2]))
	track = Monza.new(Road.new(path, survey.pit, survey))
	check(track.length == 5761, "Monza stations")
	check(track.widths.size() == track.length, "Missing driving widths")
	check_grid()
	check_dynamics()
	check_timing()
	check_lap()
	check_digital_lap()
	print("Drive simulation checks finished, failures = ", failures)
	quit(int(failures > 0))


## Optional 30 fps movie of the same lap for a visual review. This driver
## lives entirely in the tests directory, which is excluded from exports.
func film():
	var viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	viewer.open_drive()
	var d = viewer.drive
	track = d.track
	d.controls.select(-1)
	d.action("steering_help/0")
	d.action("braking_help/0")
	d.panel.draw.connect(
		func():
			var rect := Rect2(d.panel.size.x / 2. - 104., d.panel.size.y - 64., 208., 36.)
			d.panel.box(rect, d.panel.DARK, 8)
			d.panel.caption(rect, "AUTOMATED TEST LAP", 13)
	)
	for frame in 60:
		await process_frame
	d.resume()
	check(not d.paused, "Cannot start the filmed lap")
	var car: Car = d.car
	for frame in 6000:
		var input := command(car)
		d.controls.lever_demand = input.y
		car.advance(1. / 30., input)
		var s := car.station
		d.onboard = (s > 350 and s < 1150) or (s > 2210 and s < 3120) or (s > 4550 and s < 5390)
		d.present()
		d.sound.mix_state(car, 1. / 30.)
		d.panel.queue_redraw()
		viewer.scenery.present(car.running_time)
		await process_frame
		if car.stopped or (car.lap.number > 1 and car.lap.elapsed > 2.5):
			break
	check(car.lap.completed == 1 and car.lap.last_valid, "Failed filmed lap")
	print("Filmed Monza test lap in %.3f s" % car.lap.last_time)
	# A fixed-fps headless run can finish before the next audio buffer.
	var motor: WeakRef = weakref(d.sound.motor.get_stream_playback())
	var wind: WeakRef = weakref(d.sound.air.get_stream_playback())
	d.sound.silence()
	var deadline := Time.get_ticks_msec() + 500
	while (motor.get_ref() or wind.get_ref()) and Time.get_ticks_msec() < deadline:
		await process_frame
	check(not motor.get_ref() and not wind.get_ref(), "Audio still active after stopping")
	viewer.queue_free()
	quit(int(failures > 0))


func check_grid():
	var misses := 0
	var errors := 0
	var min_room := INF
	for i in track.length:
		var p := track.points[i]
		var axis := track.direction(i)
		var side := Vector2(-axis.y, axis.x)
		var body := track.pose(p, axis, i)
		if not body.is_finite() or absf(body.basis.determinant() - 1.) > .001:
			errors += 1
		for s in [-1., 1.]:
			min_room = minf(min_room, track.limit(i, s, axis) - track.widths[i])
			var near_edge: Vector2 = p + side * (track.widths[i] - 1.35) * s
			var projection := track.project(near_edge, i)
			if absf(wrapf(projection - i, -2880., 2881.)) > .4:
				errors += 1
			var rim := track.pose(near_edge, axis, projection)
			for hub in [Vector3(1.74, .36, .832), Vector3(-1.83, .36, -.791)]:
				var height := track.vehicle.surface_distance(rim * hub, -rim.basis.y, .392)
				if absf(height - .392) > .055:
					misses += 1
	check(min_room > -.4, "A straight run on the painted track can hit a recovery limit")
	check(errors == 0, "Mismatched practice strip at %d stations" % errors)
	check(misses == 0, "No tyre contact at %d edge samples" % misses)


func check_dynamics():
	var car := Car.new(track)
	var origin := car.position
	for i in 60:
		car.advance(1. / 60., Vector3.ZERO)
	check(car.position == origin and car.speed == 0., "Car moved at rest")
	for i in 180:
		car.advance(1. / 60., Vector3(0, 1, 0))
	var before := car.speed
	check(before * 3.6 > 105. and car.gear >= 2, "Acceleration or automatic shifts")
	car.advance(Car.STEP, Vector3(0, 1, 1))
	check(car.brake > 0. and car.brake < .1 and car.throttle == 0., "Brake onset and priority")
	for i in 150:
		car.advance(1. / 60., Vector3(0, 1, 1))
	check(car.speed == 0. and car.gear == 1, "Brake must stop without reversing")
	car.restart()
	for i in 2400:
		car.advance(1. / 120., Vector3(0, 1, 0))
		if car.stopped:
			break
	check(
		car.stopped and car.station > 850. and car.station < 920.,
		"Full throttle should miss Rettifilo"
	)
	check(car.lap.number == 1 and not car.lap.valid and car.lap.completed == 0, "Excursion scored")
	car.recover()
	check(
		not car.stopped and car.station == 370. and car.speed == 0., "Recovery before the chicane"
	)
	check(not car.lap.valid and car.lap.completed == 0, "Recovery awarded a lap")
	car.restart()
	check(car.lap.number == 0 and car.station == Monza.APPROACH, "Fresh start")
	var left := Car.new(track)
	var right := Car.new(track)
	for i in 80:
		left.advance(1. / 60., Vector3(-.25, 1, 0))
		right.advance(1. / 60., Vector3(.25, 1, 0))
	check(left.lateral < -.5 and right.lateral > .5, "Player cannot choose both sides of the road")
	check(left.yaw > 0. and right.yaw < 0., "Wheel heading signs")


func check_timing():
	var clock := Lap.new(track.gates, track.sectors)
	clock.advance(5760.8, .2, 5761, .01, true)
	check(
		clock.number == 1 and absf(clock.elapsed - .005) < .00001, "Fractional timing-line crossing"
	)
	clock.advance(.2, 5760.8, 5761, .01, false)
	check(not clock.valid and clock.completed == 0, "Reversing over line")
	clock.advance(5760.8, .2, 5761, .01, true)
	check(not clock.last_valid and clock.completed == 0, "Rocking over line awards time")
	for gate in clock.gates.slice(1):
		clock.advance(gate - .1, gate + .2, 5761, .01, true)
	clock.advance(5760.8, .2, 5761, .01, true)
	check(clock.completed == 0 and not clock.last_valid, "Missed checkpoint awarded a lap")
	clock.advance(3200., 2., 5761, .01, true)
	check(not clock.valid and clock.completed == 0, "Large relocation counted as finish")


func command(car: Car) -> Vector3:
	return pilot.command(car)


func check_digital_lap():
	# Pulse the keyboard inputs at 12 Hz. This exercises the steering ramp
	# without access to fractional steering, throttle or brake commands.
	var car := Car.new(track)
	for sample in 2160:
		var desired := command(car)
		var turn := signf(desired.x)
		if absf(desired.x) < .02 or car.steer * turn >= absf(desired.x) + .16:
			turn = 0.
		var keys := Vector3(turn, float(desired.y > .05), desired.z)
		car.advance(1. / 12., keys, true)
		if car.stopped or car.lap.number > 1:
			break
	check(car.lap.completed == 1 and car.lap.last_valid, "Keyboard-only lap failed")


func check_lap():
	var car := Car.new(track)
	var recorded := PackedVector3Array()
	var sectors := PackedInt32Array()
	var highest := 0
	for sample in 6000:
		var input := command(car)
		recorded.append(input)
		car.advance(1. / 30., input)
		highest = maxi(highest, car.gear)
		if car.lap.number and (sectors.is_empty() or car.lap.sector != sectors[-1]):
			sectors.append(car.lap.sector)
		if car.stopped or car.lap.number > 1:
			break
	check(car.lap.completed == 1 and car.lap.last_valid and not car.stopped, "Failed driving lap")
	check(car.lap.last_time > 75. and car.lap.last_time < 130., "Unexpected timed lap")
	check(sectors == PackedInt32Array([1, 2, 3, 1]), "Sector order")
	check(highest == 8, "Did not reach top gear")
	for hz in [60, 120]:
		var other := Car.new(track)
		var order := PackedInt32Array()
		for action in recorded:
			for frame in hz / 30:
				other.advance(1. / hz, action)
				if other.lap.number and (order.is_empty() or other.lap.sector != order[-1]):
					order.append(other.lap.sector)
		check(other.lap.completed == 1 and order == sectors, "Lap or sector mismatch at %d Hz" % hz)
		check(
			absf(other.lap.last_time - car.lap.last_time) <= Car.STEP, "Timing drift at %d Hz" % hz
		)
		check(other.position.distance_to(car.position) < .1, "Position drift at %d Hz" % hz)
		check(absf(other.heading - car.heading) < .001, "Heading drift at %d Hz" % hz)
	print(
		(
			"Control replay at 30 / 60 / 120 Hz • lap %.3f s • sectors %s • gear %d"
			% [car.lap.last_time, sectors, highest]
		)
	)
