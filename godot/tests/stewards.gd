extends "strategy.gd"
## Game decisions are per-entry and use race time. No viewer or API required.
const Ruling = preload("res://drive/racing/ruling.gd")


func _initialize():
	var survey := Venues.survey(Venues.MONZA)
	var path := PackedVector3Array()
	for q in survey.path:
		path.append(Vector3(q[0], q[1], q[2]))
	car = Car.new(Monza.new(Road.new(path, survey.pit, survey)))
	car.assist.steering = 2
	car.assist.braking = 2
	sim = Race.new(car)
	formats()
	boundaries()
	collisions()
	late_contact()
	box()
	held_under_red()
	score()
	print("Stewards • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))


func formats():
	var source := sim.course.grid.duplicate(true)
	check(sim.rules == Ruling.Level.STANDARD, "Default enforcement")
	for distance in sim.course.track.distances:
		sim.restart(distance)
		sim.pit.book(1)
		for setting in [2, 0, 1]:
			sim.select_rules(setting)
			var required: bool = distance > 3 and setting > 0
			for entry in sim.cars:
				var report := entry.row.ruling
				check(report.need_change == required, "Different rules for a rival")
				if entry.human:
					continue
				if required:
					var changes := false
					for visit in entry.plan:
						changes = changes or visit.compound != entry.compound
					check(changes and entry.pit_start < INF, "Missing plan " + entry.row.code)
				elif entry.number == 22:
					check(entry.plan.is_empty() and entry.pit_start == INF, "Leaked fallback")
			check(sim.pit.requested == int(distance > 1), "Lost planned stop")
			var mine := sim.player.row.ruling
			sim.choose_start("SOFT")
			check(mine.compounds == PackedStringArray(["SOFT"]), "Wrong set counted")
			sim.player.fit("SOFT")
			check(mine.need_change == required, "Same-compound loophole")
			mine.classify(50000, distance)
			check(mine.disqualified == required, "Illegal finish")
			sim.choose_start("MEDIUM")
			sim.player.fit("HARD")
			mine.classify(50000, distance)
			check(not mine.disqualified, "Legal result excluded")
			sim.choose_start("MEDIUM")
	check(sim.course.grid == source, "Modified the survey or the recording")
	sim.advance(.1, Vector3.UP, false)
	sim.select_rules(0)
	check(sim.rules == Ruling.Level.STANDARD, "Changed rules after lights")
	sim.restart(10)
	check(sim.player.row.ruling.log.is_empty(), "Race log leaked across restart")


func excursion(record: Ruling, t: float):
	for i in 40:
		record.limits(i < 20 or i == 23, 1, t + i * .04)


func boundaries():
	var relaxed := Ruling.new()
	relaxed.configure(Ruling.Level.RELAXED, 10, "MEDIUM")
	relaxed.penalise("Passed NOR under caution", 5, 1, 20.)
	check(relaxed.summary() == "1 warning" and not relaxed.outstanding, "Warning only")
	for mode in 3:
		var report := Ruling.new()
		report.configure(mode, 1, "SOFT")
		report.excused_until = 1.
		excursion(report, 0.)
		check(not report.cuts, "Forced off counted")
		for i in range(1, 5):
			excursion(report, i * 2.)
			check(report.cuts == i, "Double-counted an excursion")
		check(report.outstanding == [0, 5, 25][mode], "Incorrect track penalty")
		check(report.warnings == [4, 3, 1][mode], "Track warnings")
	sim.restart(3)
	car.spawn(440)
	var axis := car.track.direction(440)
	car.lateral = car.track.widths[440] + 1.5
	car.position += Vector2(-axis.y, axis.x) * car.lateral
	sim.advance(.125, Vector3.ZERO, false)
	check(car.outside and sim.player.row.ruling.cuts == 1, "Real tyre footprint missed")
	sim.advance(.125, Vector3.ZERO, false)
	check(sim.player.row.ruling.cuts == 1, "Count per physics tick")
	var rival := sim.rivals[0]
	rival.row.progress = 512.
	rival.lane = car.track.widths[512] + 1.5
	rival.speed = 0.
	sim.course.sample(rival)
	sim.advance(.125, Vector3.ZERO, false)
	check(rival.row.ruling.cuts == 1, "Rival track limit missed")


func strike(trailing: Entry, front: Entry, speed: float, lateral: float, t: float):
	for entry in [trailing, front]:
		entry.row.progress = 400. if entry == trailing else 405.55
		entry.lane = lateral if entry == front else 0.
		entry.speed = 45. if entry == front else speed
		sim.course.sample(entry)
		if entry.human:
			car.position = entry.position
			car.heading = entry.axis.angle()
			car.station = entry.station
			car.speed = entry.speed
	var pair: Array[Entry] = [front, trailing]
	sim.contact.solve(pair, car, t)


func collisions():
	sim.restart(3)
	var rival := sim.rivals[0]
	var a := sim.player.row.ruling
	var b := rival.row.ruling
	strike(sim.player, rival, 49., 0., 12.)
	strike(sim.player, rival, 57., 1.8, 14.)
	check(not a.outstanding and not b.outstanding, "Scrape assigned blame")
	strike(sim.player, rival, 56., .2, 16.)
	strike(sim.player, rival, 56., .2, 16.05)
	check(a.outstanding == 5 and a.collisions == 1 and not b.outstanding, "Rear contact")
	strike(rival, sim.player, 61., -.1, 20.)
	check(b.outstanding == 10 and a.outstanding == 5, "AI blame")
	strike(sim.rivals[1], rival, 55., .2, 24.)
	check(sim.rivals[1].row.ruling.outstanding == 5, "Rival contact ignored")


func late_contact():
	# Same closing speed with the two measured lap-42 separations.
	# A clear rear hit after the last service must still adjust the finish.
	for offset in [1.05, 1.46]:
		sim.restart(53)
		var player := sim.player
		player.fit("HARD" if player.compound != "HARD" else "MEDIUM")
		player.row.laps = 41
		strike(player, sim.rivals[0], 58., offset, 4214.)
		var ruling := player.row.ruling
		var seconds := 5 if offset < 1.35 else 0
		check(sim.contact.severity >= 8., "Missing late impact")
		check(ruling.outstanding == seconds and not ruling.served, "Wrong late contact ruling")
		sim.board.crossing(player.row, 53, 4706000)
		check(player.row.score_ms == 4706000 + 1000 * seconds, "Incorrect finish adjustment")


func box():
	approach()
	var r := sim.player.row.ruling
	r.penalise("Track limits", 5, 1, 0.)
	check(until_index(sim.player.box), "No arrival for penalty")
	var visit := sim.pit.visit
	check(is_equal_approx(visit.work_time - visit.box_time, 5.), "Missing hold")
	for i in 39:
		sim.advance(.125, Vector3.UP, false)
	check(r.held == 5 and not r.served and not visit.fitted, "Work during penalty")
	check(car.speed == 0. and sim.pit.penalty_left > 0., "Left box early")
	for i in 5:
		sim.advance(.125, Vector3.UP, false)
	check(r.served == 5 and not r.outstanding and not visit.fitted, "Penalty clock")
	for i in 24:
		sim.advance(.125, Vector3.UP, false)
	check(absf(visit.release_time - visit.box_time - 7.725) < .001, "Wrong release")
	check(r.classify(30000, 10) == 30000 and not r.disqualified, "Double penalty at flag")
	sim.restart(10)
	var rival := sim.rivals[0]
	rival.row.ruling.penalise("Contact", 10, 1, 0.)
	rival.row.progress = (
		rival.pit_start + (rival.box + .01) * sim.course.span / (sim.course.pit.size() - 1)
	)
	sim.course.move(rival, 12., 10)
	sim.course.move(rival, 21., 10)
	check(rival.stopped and rival.row.ruling.held == 10, "AI hold")
	sim.course.move(rival, 25., 10)
	check(not rival.stopped and rival.row.ruling.served == 10, "AI penalty not served")


func held_under_red():
	approach()
	var ruling := sim.player.row.ruling
	ruling.penalise("Contact", 10, 1, 0.)
	check(until_index(sim.player.box), "No stop before suspension")
	var d := sim.control
	d.transition(Race.Director.Phase.STOPPING, sim.time)
	for i in 60:
		sim.advance(.125, Vector3.UP, false)
		if d.suspended:
			break
	var left := sim.pit.penalty_left
	var visit := sim.pit.visit
	check(d.suspended and left > 0., "Red flag did not reach active penalty")
	for i in 50:
		sim.advance(.125, Vector3.UP, false)
	check(sim.pit.penalty_left == left and not visit.fitted, "Served time under red")
	check(ruling.held == 10 and not ruling.served, "Penalty cleared in suspension")
	for i in 130:
		sim.advance(.125, Vector3.UP, false)
		if visit.release_time > 0.:
			break
	check(absf(visit.release_time - visit.box_time - 12.725) < .001, "Hold after restart")
	check(ruling.served == 10 and not ruling.outstanding and visit.fitted, "Lost tyre change")


func score():
	sim.restart(10)
	var b := sim.board
	for entry in sim.cars:
		if entry != sim.rivals[1]:
			entry.fit("HARD" if entry.compound != "HARD" else "MEDIUM")
	b.player.ruling.penalise("Track limits", 5, 9, 999.)
	var rival := sim.rivals[0].row
	b.crossing(b.player, 10, 1000000)
	b.crossing(rival, 10, 1004000)
	b.crossing(sim.rivals[1].row, 10, 1000500)
	for i in range(2, sim.rivals.size()):
		b.crossing(sim.rivals[i].row, 9, 1000030 + i)
	b.rank()
	check(b.chequered_ms == 1000000 and b.player.end_ms == 1000000, "Moved physical flag")
	check(b.player.score_ms == 1005000 and b.position == 2 and b.order[0] == rival, "Reorder")
	check(b.player.road_place == 1 and b.order[-1].ruling.disqualified, "DSQ or on-road result")
	b.crossing(b.player, 11, 1120000)
	b.rank()
	check(b.classified == 20 and b.player.score_ms == 1005000, "Double-scored")
