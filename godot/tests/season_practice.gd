extends "corner_practice.gd"
## Every Drive venue, with a full lever and Guided steering. The driver only
## sees the same brake prompts as the player. --matrix varies the reaction,
## display rate, brake pressure and power return on complete laps.
## --stress adds 50 reproducible sequences of unequal press and lift delays
## per circuit and brake setup. Run with --matrix to include the fixed cases.
const Catalog = preload("res://drive/catalog.gd")
var sections := 0
var laps := 0


func _initialize():
	controls.select(-1)
	controls.steering_help = 2
	for id in Catalog.entries:
		var survey := Venues.survey(id)
		var path := PackedVector3Array()
		for q in survey.path:
			path.append(Vector3(q[0], q[1], q[2]))
		car = Car.new(Catalog.create(id, Road.new(path, survey.pit, survey)))
		car.monitor_practice()
		car.assist.steering = controls.steering_help
		sections_at_venue()
		drive(0)
		if "--matrix" in OS.get_cmdline_user_args():
			drive(0, null, 60, .15)
			drive(0, null, 60, .32)
			drive(0, null, 30, .30, .22)
			drive(0, null, 120, .18, .08, 2)
			drive(0, null, 60, .40, .22, 0)
			drive(0, null, 60, .50, .32)
			# A lever left forward with unequal press and release delays.
			drive(0, null, 60, .25, .14, 1, .07)
			drive(0, null, 60, .25, .08, 2, .07)
		if "--stress" in OS.get_cmdline_user_args():
			for sequence in 50:
				drive(0, null, 60, .25, .14, 1, .07, sequence)
				drive(0, null, 60, .25, .08, 2, .07, sequence)
				drive(0, null, 60, .18, .08, 1, .07, sequence)
		print(car.track.title, " • ", sections, " sections • ", laps, " laps so far")
	print(
		"Season practice • ",
		sections,
		" sections × 3 • ",
		laps,
		" manual laps • ",
		checks,
		" checks • ",
		failures,
		" failures"
	)
	quit(int(failures > 0))


func sections_at_venue():
	var track := car.track
	var covered := []
	var records := {}
	check(track.sections.size() == 7, "Missing practice section on " + track.title)
	for i in track.sections.size():
		var p := Practice.new(i, records, track.sections)
		var s := p.section
		check(s.start > 0 and s.finish < track.length, "Stripe inside " + s.name)
		check(s.turn == covered.size(), "Wrong entry marker for " + s.name)
		for turn in track.turns:
			if p.includes_turn(turn):
				covered.append(turn)
		for level in [2, 1, 0]:
			drive(level, p)
		sections += 1
	check(covered == track.turns, "Missing or repeated turn on " + track.title)
	check(records.size() == 3 * track.sections.size(), "Missing separate times on " + track.title)


func drive(
	level: int,
	p: Practice = null,
	hz := 60,
	delay := .25,
	pressure := .14,
	power := 1,
	variation := 0.,
	sequence := 0
):
	var dt := 1. / hz
	var cue := BrakeCue.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 17 * car.track.id + 18 + 173 * sequence
	var prompt := false
	var down := false
	var at := -1
	car.brake_seconds = pressure
	controls.power_return = power
	car.return_seconds = Controls.RETURNS[power]
	controls.braking_help = level
	car.assist.braking = level
	var desc := "%s • %d Hz • %.0f ms" % [car.track.title, hz, delay * 1000.]
	if variation:
		desc += " ± %.0f ms • %s" % [variation * 1000., Controls.RETURN_NAMES[power]]
		desc += " • %.0f ms pressure • sequence %d" % [pressure * 1000., sequence]
	if p:
		p.reset(car)
		p.configure(controls)
		desc += " • %s • aid %d" % [p.section.name, level]
	else:
		car.flying_start()
		laps += 1
	var cut := true
	var requested := false
	for tick in (90 if p else 250) * hz:
		if p and p.waiting(dt):
			continue
		cue.update(car)
		var ask := cue.stage in [BrakeCue.Stage.BRAKE, BrakeCue.Stage.HOLD]
		if ask != prompt:
			prompt = ask
			var wait := delay + rng.randf_range(-variation, variation)
			at = tick + (ceili(wait * hz) if variation else roundi(delay * hz))
		if tick == at:
			down = prompt
		requested = requested or down
		car.advance(dt, Vector3(0., 1., float(down)), false, p)
		cut = cut and (not down or car.throttle == 0.)
		if car.stopped or (p and p.finished) or car.lap.number > 1:
			break
	check(cut, "Brake fought throttle on " + desc)
	if level:
		check(not requested, "Requested manual braking with assist on " + desc)
	if not p:
		check(requested and car.lap.last_valid and car.lap.completed == 1, "Invalid lap on " + desc)
		return
	check(p.finished and not p.reason and p.improved, "Invalid section on " + desc + " " + p.reason)
	check(
		p.time_ms > 0 and p.time_ms == p.crossings[-1] and p.crossings[1] > 0, "Splits on " + desc
	)
	check(p.entry_kmh > 0 and p.exit_kmh > 0, "Missing speeds on " + desc)
	if is_finite(p.first_brake):
		check(p.automatic == (level > 0), "Wrong brake source on " + desc)
