extends "street_racing.gd"
## Use the same approaches with either pit orientation. The isolated pairs
## keep the through car on the centreline. The field test drives from the
## pit lane against the qualifying grid with normal contact forces.
## Add --resolve to apply the solver to the isolated pairs too.
const Entry = Race.Entry
const Grid = preload("res://drive/weekend/grid.gd")
var approaches := 0
var deferred := 0
var blocked := 0
var before_fork := 0
var resolve := false
var residual := 0.


func _initialize():
	resolve = "--resolve" in OS.get_cmdline_user_args()
	for id in Catalog.entries:
		var survey := V.survey(id)
		var path := PackedVector3Array()
		for q in survey.path:
			path.append(Vector3(q[0], q[1], q[2]))
		track = Catalog.create(id, Road.new(path, survey.pit, survey))
		car = Car.new(track)
		sim = Race.new(car, 16, 10)
		for lead in [0., 1., 4., -2.]:
			for width in [2.8, 3.5]:
				for delta in [0., 4., -4.]:
					for fraction in [.96, .65, .33]:
						approach(lead, width, delta, fraction)
		if id == V.SPIELBERG:
			missed_entry()
			pit_lane_start()
	if resolve:
		print("Largest remaining overlap %.4f mm" % (residual * 1000.))
		check(residual < .0001, "Unresolved contact")
	check(approaches == 24 * 72, "Missing approach")
	check(blocked == 0, "Turned across an occupied lane")
	print(
		(
			"Pit entry • %d pairs • %d before fork • %d crossing • %d deferred • %d checks • %d failures"
			% [approaches, before_fork, blocked, deferred, checks, failures]
		)
	)
	quit(int(failures > 0))


func approach(lead: float, width: float, delta: float, fraction: float):
	sim.restart(10)
	var through := sim.player
	var caller := sim.rivals[0]
	for rival in sim.rivals:
		if not rival.row.pit and rival.plan:
			caller = rival
			break
	var pair: Array[Entry] = [through, caller]
	var fork := track.pit_in
	through.row.progress = fork - track.pit_approach_distance * fraction
	through.lane = 0.
	caller.row.progress = through.row.progress + lead
	caller.lane = -track.pit_side * width
	caller.target = caller.lane
	caller.pit_start = fork
	caller.launch = 0.
	sim.course.sample(through)
	sim.course.sample(caller)
	through.speed = sim.course.profile[int(through.station)]
	caller.speed = through.speed + delta
	check(Contact.overlap(through, caller).z == 0., track.title + " initial clearance")
	var early := false
	var crossed := false
	# Measure a potential overlap before any contact correction. The
	# approach can narrow on the road itself, well before the pit turn.
	for tick in 3600:
		if tick % 6 == 0:
			sim.traffic.plan(pair, tick * Car.STEP)
		through.speed = sim.course.profile[int(through.station)]
		through.row.progress += through.speed * Car.STEP
		sim.course.sample(through)
		sim.course.move(caller, tick * Car.STEP, 10)
		if Contact.overlap(through, caller).z > .001:
			if caller.row.pit:
				crossed = true
			else:
				early = true
		if resolve:
			car.position = through.position
			car.lateral = through.lane
			car.heading = through.axis.angle()
			car.speed = through.speed
			car.station = through.station
			sim.contact.solve(sim.traffic.pairs, car, tick * Car.STEP)
			residual = maxf(residual, Contact.overlap(through, caller).z)
		if caller.row.pit and sim.course.pit_metres(caller) > 70.:
			break
		if caller.pit_start > fork and caller.row.progress > fork + 70.:
			break
	if resolve:
		check(not sim.contact.crash and not car.crashed, "Crash at " + track.title)
	approaches += 1
	before_fork += int(early)
	blocked += int(crossed)
	if not caller.row.pit:
		deferred += 1
		check(caller.pit_start == fork + track.length and caller.visits == 0, "Missed turn")
	check(caller.row.progress > fork, "Stuck before the fork at " + track.title)


func missed_entry():
	# A car beside us at the fork prevents entry, even if we are slightly
	# ahead. Try the same call again on the next lap, never after the flag.
	for lap in [3, 9]:
		sim.restart(10)
		var caller := sim.rivals[0]
		var pair: Array[Entry] = [sim.player, caller]
		var fork: int = (lap - 1) * track.length + track.pit_in
		caller.pit_start = fork
		for driver in pair:
			driver.row.laps = lap - 1
			driver.row.progress = fork if driver == caller else fork - 1.
			driver.lane = -3. if driver == caller else 0.
			driver.speed = 42.
			sim.course.sample(driver)
		var plan := caller.plan.duplicate(true)
		sim.traffic.plan(pair, 100.)
		sim.course.move(caller, 100., 10)
		check(not caller.row.pit and not caller.visits and caller.plan == plan, "Unsafe turn")
		check(caller.pit_start == (fork + track.length if lap == 3 else INF), "Illegal stop")
		if lap == 9:
			continue
		caller.row.laps = lap
		caller.row.progress = caller.pit_start
		sim.course.sample(caller)
		sim.traffic.plan(pair.slice(1), 200.)
		sim.course.move(caller, 200., 10)
		check(caller.row.pit and not caller.visits, "Failed to enter on the next lap")
		caller.row.laps += 1
		caller.plan = [{"lap": lap + 1, "bay": caller.box}]
		sim.course.schedule(caller, 10)
		check(caller.pit_start == fork + 2 * track.length, "Returned to a passed fork")


func pit_lane_start():
	# The qualifying grid from Zhou's 10-lap season. On lap 3 Ricciardo
	# used to cross from the far side and carry Zhou into the barrier.
	var order := [1, 4, 55, 16, 63, 81, 44, 11, 31, 14, 10, 27, 22, 3, 20, 23, 18, 77, 2, 24]
	track.roster = Grid.assemble(track.roster, order, 0)
	car = Car.new(track)
	car.assist.steering = 2
	car.assist.braking = 2
	sim = Race.new(car, 24, 10)
	sim.pit.book(4)
	check(sim.player.row.queued, "Expected a pit start")
	var input := Vector3.UP
	var turned := false
	var cut_across := false
	for step in 15000:
		if sim.player.row.done or car.stopped:
			break
		input.z = brake_for_traffic()
		sim.advance(.1, input, false)
		if car.lap.number == 3 and sim.board.field[3].pit:
			turned = true
			cut_across = cut_across or sim.contact.last_code == "RIC"
	check(not cut_across, "Ricciardo cut across Zhou")
	check(turned and not car.stopped and sim.player.row.done, "Spielberg race incomplete")
