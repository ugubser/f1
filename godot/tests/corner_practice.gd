extends SceneTree
## Use the production survey and tyre forces. The manual test driver holds
## the lever forward and reacts to the previous on-screen brake instruction.
const Venues = preload("res://venues.gd")
const Road = preload("res://replay/road.gd")
const Monza = preload("res://drive/monza.gd")
const Car = preload("res://drive/car.gd")
const Controls = preload("res://drive/controls.gd")
const Practice = preload("res://drive/corner_practice.gd")
const BrakeCue = preload("res://drive/brake_cue.gd")
const Trace = preload("res://drive/lap_trace.gd")
const RATES := [30, 60, 120, 144]
const REACTIONS := [.08, .12, .16, .18, .20, .22, .25, .28, .30, .32, .35, .38, .40, .45, .50]
var car: Car
var controls := Controls.new("")
var checks := 0
var failures := 0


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
	car = Car.new(Monza.new(Road.new(path, survey.pit, survey)))
	controls.select(-1)
	car.assist.steering = 2
	check_sections()
	check_scoring()
	check_review()
	check_cues()
	if "--matrix" in OS.get_cmdline_user_args():
		for hz in RATES:
			for response in Controls.PRESSURES:
				for reaction in REACTIONS:
					manual(hz, response, reaction)
			print("Manual lap at %d Hz • 4 brake responses × 15 reaction times" % hz)
	if "--stress" in OS.get_cmdline_user_args():
		check_varied_inputs()
	print("Corner practice • ", checks, " checks • ", failures, " failures")
	quit(int(failures > 0))


func check_sections():
	var covered := []
	var times := {}
	var records := {}
	for i in car.track.sections.size():
		var p := Practice.new(i, records, car.track.sections)
		var s := p.section
		var marker: int = car.track.turns[s.turn][0]
		check(s.start < marker and s.finish > marker, "Missing first corner")
		check(s.start > 0 and s.finish < car.track.length, "Section crosses the stripe")
		for turn in car.track.turns:
			if s.start <= turn[0] and turn[0] < s.finish:
				covered.append(turn)
		for level in [2, 1]:
			controls.braking_help = level
			car.assist.braking = level
			for hz in RATES:
				p.reset(car)
				p.configure(controls)
				var desc := "%s / %d / %d Hz" % [s.name, level, hz]
				check(p.previous_ms == times.get(p.key, 0), "Wrong record " + desc)
				for tick in 30 * hz:
					if not p.waiting(1. / hz):
						car.advance(1. / hz, Vector3.UP, false, p)
					if p.finished:
						break
				check(p.finished and not p.reason and p.time_ms > 0, "Unfinished " + desc)
				check(p.time_ms == times.get(p.key, p.time_ms), "Frame-dependent time " + desc)
				check(p.improved == (hz == 30), "Tie counted as an improvement " + desc)
				check(p.crossings[-1] == p.time_ms and p.crossings[1] > 0, "Missing split " + desc)
				if hz != 30:
					check(
						p.gap_ms == 0. and p.crossings == p.previous.crossings,
						"Unequal splits " + desc
					)
				check(p.entry_kmh > 0 and p.exit_kmh > 0 and p.lowest_kmh > 0, "No speed " + desc)
				check(p.automatic == is_finite(p.first_brake), "Brake source " + desc)
				check(p.first_brake < marker - s.start or is_inf(p.first_brake), "Braked at launch")
				var time := car.running_time
				car.advance(.1, Vector3.UP, false, p)
				check(time == car.running_time and not car.lap.number, "Continued after finish")
				times[p.key] = p.time_ms
		manual(60, .14, .25, p)
		print("%s • rolling start %d km/h • manual %.3f s" % [s.name, s.kmh, p.time_ms * .001])
	check(covered == car.track.turns, "Lost or duplicated a turn")
	check(records.size() == 3 * car.track.sections.size(), "Overlapping aid groups")


func check_varied_inputs():
	var records := {}
	var attempts := 0
	for i in car.track.sections.size():
		var p := Practice.new(i, records, car.track.sections)
		for level in [2, 1]:
			controls.braking_help = level
			car.assist.braking = level
			for ramp in Controls.RETURNS.size():
				controls.power_return = ramp
				car.return_seconds = Controls.RETURNS[ramp]
				for response in Controls.PRESSURES:
					car.brake_seconds = response
					for style in 6:
						random_attempt(p, style, 5000000 + attempts)
						attempts += 1
	print("Assisted rolling starts with variable inputs and frame times • ", attempts)


func random_attempt(p: Practice, style: int, seed_value: int):
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	p.reset(car)
	p.configure(controls)
	var change := 0.
	var release := 0.
	var twist := 0.
	var power := 0.
	var cut := true
	while not p.finished and car.running_time < 60.:
		if car.running_time >= change:
			change = car.running_time + rng.randf_range(.16, .95)
			twist = rng.randf_range(-1., 1.)
			if style % 2:
				twist = signf(twist)
			power = rng.randf_range(.62, 1.) if style > 2 else 1.
			if rng.randf() < .17:
				release = car.running_time + rng.randf_range(.06, .33)
		var pressing := car.running_time < release
		var command := Vector3(twist, power, float(pressing))
		car.advance(rng.randf_range(.005, .043), command, false, p)
		cut = cut and (not pressing or car.throttle == 0.)
	var desc := "%s, seed %d" % [p.section.name, seed_value]
	check(p.finished and not p.reason and p.time_ms > 0, "Incomplete " + desc)
	check(cut, "Brake fought the lever at " + desc)
	if p.previous_ms:
		check(p.gap_ms == p.time_ms - p.previous_ms, "Bad finish comparison " + desc)


func check_scoring():
	var records := {}
	var p := Practice.new(0, records, car.track.sections)
	p.reset(car)
	p.configure(controls)
	var key := p.key
	records[key] = {"time_ms": 24000, "crossings": p.crossings.duplicate()}
	records[key].crossings[-1] = 24000
	p.reset(car)
	p.configure(controls)
	check(p.previous_ms == 24000 and p.time_ms == 0, "Stale result after reset")
	controls.power_return = 2
	p.configure(controls)
	check(not p.reason.is_empty(), "Changed aids without invalidating")
	car.station = p.section.finish + .5
	car.running_time = 12.
	p.observe(car, p.section.finish - .5, Car.STEP)
	check(
		not p.improved and records[key].time_ms == 24000, "Mixed-aid result overwrote a clean run"
	)
	controls.power_return = 1
	for fault in ["outside", "wrong_way", "crashed"]:
		p.reset(car)
		p.configure(controls)
		car.set(fault, true)
		car.station = p.section.finish + .5
		car.running_time = 12.
		p.observe(car, p.section.finish - .5, Car.STEP)
		check(p.finished and p.reason and not p.improved, "Scored " + fault)
		check(records[key].time_ms == 24000, "Invalid attempt replaced a best")
	p.reset(car)
	p.configure(controls)
	car.station = p.section.finish + .5
	car.running_time = 12.
	p.observe(car, p.section.finish - .5, Car.STEP)
	check(p.improved and p.time_ms == 11996 and records[key].time_ms == 11996, "Fractional finish")
	check(p.gap_ms == -12004, "Comparison lost the previous best")
	p.record_crossings(p.section.finish - .5, p.section.finish + .5, 15., Car.STEP)
	check(p.crossings[-1] == 11996, "Counted the same crossing twice")


func check_review():
	var trace := Trace.new()
	trace.stations = PackedFloat32Array([400, 420, 1010, 1030])
	trace.times = PackedInt32Array([0, 200, 10000, 10200])
	var s: Dictionary = car.track.sections[0]
	check(Practice.segment_ms(trace, s, 200.) == 10000, "Wrong interpolated crossings")
	check(Practice.segment_ms(trace, s, 199.) == 0, "Bridged missing reference data")
	check(Practice.segment_ms(trace, car.track.sections[1], INF) == 0, "Extrapolated past the end")
	var rows: Array[Vector2i] = [Vector2i(33, 0), Vector2i(21, 32), Vector2i(50, 37)]
	check(Practice.biggest_loss(rows) == 2, "Suggested a missing comparison or a time gain")


func check_cues():
	var cue := BrakeCue.new()
	car.flying_start()
	car.assist.braking = 0
	car.advance(.125, Vector3.UP)
	check(car.throttle > 0., "Missing power before brake tap")
	var now := car.running_time
	car.advance(Car.STEP * .4, Vector3(0., 1., 1.))
	check(car.running_time == now and not car.throttle, "Brake did not cut power between ticks")
	car.advance(Car.STEP * .6, Vector3.UP)
	check(car.brake > 0. and not car.throttle, "Dropped a brake tap between ticks")
	car.advance(Car.STEP * .4, Vector3(0., 1., 1.))
	car.clear_inputs()
	car.advance(Car.STEP, Vector3.UP)
	check(not car.brake and not car.manual_brake and car.throttle > 0., "Stale tap after pause")
	car.rolling_start(710, 330)
	car.assist.braking = 2
	car.assist.brake_request = .6
	cue.update(car)
	check(cue.stage == BrakeCue.Stage.AUTO, "Asked for a button during automatic braking")
	car.manual_brake = true
	cue.update(car)
	check(cue.stage == BrakeCue.Stage.HOLD, "Driver could not override automatic braking")
	car.speed = 13.
	cue.update(car)
	check(cue.stage == BrakeCue.Stage.RELEASE, "No release signal")
	car.station = 878.
	cue.update(car)
	check(cue.stage == BrakeCue.Stage.RELEASE, "Turn change cancelled release")
	car.manual_brake = false
	car.brake = .12
	cue.update(car)
	check(cue.stage == BrakeCue.Stage.RELEASE, "Re-armed while brake pressure remained")
	cue.reset()
	check(cue.turn.is_empty() and cue.stage == BrakeCue.Stage.APPROACH, "Stale instructions")
	# The 30 Hz regression was a late second stop in the first chicane.
	manual(30, .14, .22)
	manual(60, .14, .16)
	manual(120, .14, .25)


func manual(hz: int, response: float, delay: float, p: Practice = null):
	var cue := BrakeCue.new()
	car.brake_seconds = response
	car.assist.braking = 0
	controls.braking_help = 0
	if p:
		p.reset(car)
		p.configure(controls)
	else:
		car.flying_start()
	var queue := []
	queue.resize(roundi(delay * hz))
	queue.fill(false)
	var presses := 0
	var held := false
	var interlock := true
	var pre_entry := 0
	for i in 160 * hz:
		cue.update(car)
		queue.append(cue.stage == BrakeCue.Stage.BRAKE or cue.stage == BrakeCue.Stage.HOLD)
		var brake: bool = queue.pop_front()
		if brake and not held:
			presses += 1
			if car.station < 840.:
				pre_entry += 1
		held = brake
		car.advance(1. / hz, Vector3(0., float(not brake), float(brake)), false, p)
		interlock = interlock and (not brake or car.throttle == 0.)
		if car.stopped or (p and p.finished) or car.lap.number > 1:
			break
	var desc := "%d Hz / %d ms / %d ms" % [hz, response * 1000., delay * 1000.]
	check(interlock and presses > 0, "No manual brake cutoff " + desc)
	if p:
		check(p.finished and p.improved and not p.reason, "Manual " + p.section.name)
		check(not p.automatic and is_finite(p.first_brake), "No manual brake point")
	else:
		check(car.lap.last_valid and car.lap.completed == 1, "Invalid manual lap " + desc)
		check(pre_entry == 1, "Flickering brake prompt on the first approach " + desc)
