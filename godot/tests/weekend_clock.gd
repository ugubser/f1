extends "street_racing.gd"
## Re-measure the sector references, rather than checking a table against
## another copy. Exercise the stripe either side of the session deadline.
const Run = preload("res://drive/weekend/run.gd")
const Weekend = Run.Weekend
const Timing = Run.Timing


func _initialize():
	for id in Catalog.entries:
		var survey := V.survey(id)
		var path := PackedVector3Array()
		for p in survey.path:
			path.append(Vector3(p[0], p[1], p[2]))
		track = Catalog.create(id, Road.new(path, survey.pit, survey))
		for level in [0, 1]:
			car = Car.new(track)
			car.assist.steering = 2
			car.assist.braking = 2 - level
			var w := Weekend.new(track.roster, 16, 2, level, 1, 0, Timing.CarSpec.Mode.EQUAL)
			for compound in 2:
				var label := "%s %d %d" % [track.title, level, compound]
				if compound:
					car.flying_start()
					car.practice_set.fit("SOFT", true)
					car.tyres.condition = car.practice_set.peak_grip
				else:
					var start := Run.new(w, car)
					check(
						start.waiting(.1) and is_zero_approx(car.running_time), label + " countdown"
					)
				for i in 2400:
					if car.lap.number > 1 or car.stopped:
						break
					car.advance(.1, Vector3.UP)
				var t := car.lap.last_splits
				var code := "Q1" if compound else "FP1"
				var target := w.clock.baseline(code)
				print(label, "  ", t)
				check(car.lap.last_valid and t.size() == 3, label + " missed lap")
				for i in t.size():
					# Allow tiny platform differences in floating point.
					check(absi(t[i] - target[i]) <= 35, label + " sector " + str(i))
				check(w.clock.sectors(code, target[2]) == target, label + " target split")
	check_clock()
	print("Weekend clocks • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))


func check_clock():
	var w := Weekend.new(track.roster, 16, 2, 0, 1, 0)
	w.accept({"kind": "skip", "stage": "FP1"})
	var first := Run.new(w, car)
	var total := w.remaining
	check(total == 1080000 or total == 720000, "Q1 / SQ1 duration")
	first.observe(car)
	check(not first.finished and first.left(car) == total, "Clock before release")
	car.running_time = (total - 1) * .001
	first.observe(car)
	check(not first.finished, "Session ended early")
	car.running_time = total * .001
	first.observe(car)
	check(first.finished and first.action.cause == Weekend.Cause.EXPIRED, "Out lap exemption")
	var lap := Run.new(w, car)
	car.running_time = total * .001 + 99.991
	car.lap.number = 2
	car.lap.last_valid = true
	car.lap.last_time = 100.
	car.lap.last_splits = PackedInt32Array([32000, 66000, 100000])
	car.lap.elapsed = .002
	lap.observe(car)
	check(
		lap.action.elapsed == total + 99989 and not lap.action.cause, "Did not apportion last step"
	)
	check(
		w.accept(lap.action) and w.current.valid == 1 and not w.can_run, "Lap in progress at zero"
	)
	check(not w.accept(lap.action), "Second run after flag")
	for cause in [
		Weekend.Cause.LIMITS, Weekend.Cause.IMPACT, Weekend.Cause.OFF_TRACK, Weekend.Cause.ABANDONED
	]:
		w = Weekend.new(track.roster, 16, 2, 0, 1, 0)
		lap = Run.new(w, car)
		if cause == Weekend.Cause.ABANDONED:
			lap.abandon(car)
		elif cause == Weekend.Cause.LIMITS:
			car.lap.number = 2
			car.lap.last_valid = false
			lap.observe(car)
		else:
			car.stopped = true
			car.crashed = cause == Weekend.Cause.IMPACT
			lap.observe(car)
		check(
			lap.finished and lap.action.cause == cause and w.accept(lap.action),
			"Run cause " + str(cause)
		)
		check(not w.current.best and w.current.runs == 1, "Invalid time on timing sheet")
