extends SceneTree
## Offline tests. All playback changes below come from the explicit test
## client. Real field motion and rendering are checked in grand_prix.mjs.
const Venues = preload("res://venues.gd")
const Road = preload("res://replay/road.gd")
const Monza = preload("res://drive/monza.gd")
const Monaco = preload("res://drive/monaco.gd")
const Standings = preload("res://drive/standings.gd")
const RaceClock = preload("res://drive/race_clock.gd")
const Opponents = preload("res://drive/opponents.gd")
const RaceHUD = preload("res://drive/race_hud.gd")
const Lap = preload("res://drive/lap.gd")


class TestClient:
	var generation := 1
	var active := false
	var loaded := false
	var busy := false
	var error := ""
	var status := "Loading"
	var commands := []
	var motion := preload("res://replay/motion.gd").new()
	var sequence := 0
	var origin: int
	var last: int
	var entries := []

	func _init(board: Standings):
		origin = int(board.course.start)
		last = board.last_recorded_ms
		for n in board.course.targets:
			entries.append({"driverNumber": int(n), "abbreviation": n, "color": "#e6182c"})

	func start(id):
		active = id == 9590
		generation += 1

	func command(data: Dictionary, _settings := false):
		commands.append(data)

	func stop():
		generation += 1
		active = false
		loaded = false
		motion.reset()

	func window(ms: int, play: bool, speed := 1, coverage := 3000):
		sequence += 1
		var now := Time.get_ticks_msec()
		var view := {
			"source": "history",
			"sequence": sequence,
			"motionEpoch": str(sequence),
			"serverTime": now,
			"session": {"key": 9590},
			"totalLaps": 53,
			"settings": {"overlays": {"estimatedLines": true}},
			"playback":
			{
				"start": origin,
				"end": origin + last,
				"time": origin + ms,
				"playing": play,
				"speed": speed
			},
			"cars": entries
		}
		motion.snapshot(view, now)
		motion.coverage = mini(origin + last, origin + ms + coverage)
		loaded = true


var track: Monza
var checks := 0
var errors := 0


func check(value: bool, why: String):
	checks += 1
	if not value:
		push_error(why)
		errors += 1


func road(id: int) -> Road:
	var survey := Venues.survey(id)
	var path := PackedVector3Array()
	for p in survey.path:
		path.append(Vector3(p[0], p[1], p[2]))
	return Road.new(path, survey.pit, survey)


func _initialize():
	track = Monza.new(road(Venues.MONZA))
	test_restart()
	test_grid_laps()
	test_placement()
	test_scores()
	test_clock()
	test_failure()
	print("Grand Prix rules • %d checks • %d errors" % [checks, errors])
	quit(int(errors > 0))


func test_restart():
	var b := Standings.new(Monaco.new(road(Venues.MONACO)))
	var cars := {}
	for n in b.course.restart + b.withdrawn:
		cars[int(n)] = {"abbreviation": str(n), "color": "#fedcba"}
	var state := {
		"source": "history",
		"session": {"key": 9523},
		"totalLaps": 78,
		"playback": {"start": 1716731040121, "end": 1716737247298}
	}
	check(b.matches(state, cars), "Rejected 2024 Monte Carlo recording")
	state.playback.start = b.course.start
	check(not b.matches(state, cars), "Confused programme start with lights out")
	check(b.distances == [1, 3, 76] and b.slot == 1 and b.skipped == 2, "Restart distances")
	b.setup(cars, 1)
	check(b.field.size() == 16 and b.recorded.size() == 16, "Missing restart or phantom car")
	check(b.recorded[0].score_ms == 86092, "First crossing from restart")
	var entry: Standings.Entry = b.field[81]
	b.observe(entry, 3234., 3277, 2)
	check(entry.progress == -43., "Credited a lap on the grid")
	b.observe(entry, .25, 3277, 3)
	check(entry.progress == .25, "Opening stripe charged a lap")
	b.setup(cars, 76)
	check(b.order.size() == 16 and b.recorded.size() == 20, "Combined the fields")
	check(b.recorded[0].laps == 78 and b.recorded[0].score_ms == 8595554, "Original elapsed time")
	check(b.recorded[1].score_ms - b.recorded[0].score_ms == 7152, "Original P2 gap")
	for i in range(16, 20):
		check(b.recorded[i].retired and b.recorded[i].laps == 0, "Incorrect DNF")
	check(b.field[16].score_ms == 5962590 and b.field[16].laps == 76, "Restart elapsed time")
	check(not b.crossing(60, b.chequered_ms - 1, true), "Premature lapped finish")
	check(b.crossing(61, b.chequered_ms + 1, true) and b.position == 16, "No lapped flag")
	check(b.recorded[0].code != "YOU" and b.order[-1].code == "YOU", "Mixed scoreboards")


func test_grid_laps():
	var lap := Lap.new(track.gates, track.sectors)
	lap.start_grid()
	check(lap.number == 1 and lap.next == 0 and lap.valid, "Must time from the standing start")
	for i in 4:
		lap.advance(.25, 5760.75, 5761, .01, false)
		lap.advance(5760.75, .25, 5761, .01, true)
	check(lap.number == 1 and not lap.valid and not lap.completed, "Rocking across the stripe")
	for gate in lap.gates:
		lap.advance(gate - .2, gate + .3, 5761, .01, true)
	lap.advance(5760.75, .25, 5761, .01, true)
	check(lap.number == 2 and not lap.last_valid, "Invalid laps count for distance only")
	check(is_equal_approx(lap.elapsed, .005), "Missing fractional finish")
	for gate in lap.gates:
		lap.advance(gate - .2, gate + .3, 5761, .01, true)
	lap.advance(5760.75, .25, 5761, .01, true)
	check(lap.number == 3 and lap.last_valid and lap.completed == 1, "New clean lap")


func test_placement():
	var b := Standings.new(track)
	var client := TestClient.new(b)
	client.window(0, false)
	var m = client.motion
	check(b.matches(m.state, m.cars), "Session check")
	m.state.source = "live"
	check(not b.matches(m.state, m.cars), "Accepted live")
	m.state.source = "history"
	m.state.session.key = 9523
	check(not b.matches(m.state, m.cars), "Accepted Monaco")
	m.state.session.key = 9590
	m.state.playback.start += 1
	check(not b.matches(m.state, m.cars), "Wrong start time")
	m.state.playback.start -= 1
	m.state.playback.end -= 100
	check(not b.matches(m.state, m.cars), "Truncated recording")
	m.state.playback.end += 100
	var incomplete: Dictionary = m.cars.duplicate()
	incomplete.erase(16)
	check(not b.matches(m.state, incomplete), "Missing player seat")
	incomplete[99] = {}
	check(not b.matches(m.state, incomplete), "Wrong field")
	b.setup(m.cars, 53)
	var row: Standings.Entry = b.field[81]
	b.observe(row, 5760.5, 5761, 1)
	b.observe(row, .5, 5761, 1)
	check(is_equal_approx(row.progress, 5761.5), "Stripe wrap lost a lap")
	b.observe(row, 5760.8, 5761, 2)
	check(absf(row.progress - 5760.8) < .01, "Stripe jitter gained a lap")
	b.rank(5760.)
	check(b.position == 2, "Player should follow McLaren")
	row.missing = true
	b.rank(5800.)
	check(not b.position and b.missing == 1, "Invented running position during a gap")
	b.observe(row, 101., 5761, 2)
	b.rank(5800.)
	check(b.position == 2 and not b.missing, "Lost order after a gap")
	check(RaceHUD.difference(row, b.player, 5761) == "+62 m", "Short gap")
	row.progress = b.player.progress + 6100
	check(RaceHUD.difference(row, b.player, 5761) == "+1 LAP", "Lapped player")
	row.progress = b.player.progress + 12000
	check(RaceHUD.difference(b.player, row, 5761) == "-2 LAPS", "Lapped rival")
	var lapped: Standings.Entry = b.field[31]
	lapped.done = true
	lapped.progress = 52 * 5761.
	row.progress = lapped.progress + 105.
	check(Standings.running_ahead(row, lapped), "A lapped finisher jumped the lead lap")
	check(not Standings.running_ahead(lapped, row), "Asymmetric order at the flag")
	var retired: Standings.Entry = b.field[22]
	retired.progress = 7 * 5761.
	check(Standings.running_ahead(retired, b.player), "Leaked a future retirement")
	retired.done = true
	check(Standings.running_ahead(b.player, retired), "Retired opponent still racing")
	check(Opponents.fade(Vector2(20, 0), Vector2.RIGHT, 29.) == 0., "Distant car faded")
	check(Opponents.fade(Vector2(0, 3), Vector2.RIGHT, 8.) == 0., "Adjacent car faded")
	check(Opponents.fade(Vector2.ZERO, Vector2.RIGHT, 8.) > .85, "Blocked player")
	check(Opponents.fade(Vector2(-9, 0), Vector2.RIGHT, 2.5) > .85, "Blocked chase camera")


func test_scores():
	var b := Standings.new(track)
	var client := TestClient.new(b)
	client.window(0, false)
	var cars := client.motion.cars
	for laps in [1, 3, 53]:
		b.setup(cars, laps)
		check(b.order.size() == 20 and b.recorded.size() == 20, "Wrong field size")
		check(b.field[16] not in b.order and b.player not in b.recorded, "Duplicate Ferrari")
		check(b.field[22].retired == (laps == 53), "Retirement leaked into shorter challenges")
		check(b.field[81].score_ms == {1: 88152, 3: 258571, 53: 4483391}[laps], "Wrong target")
		check(b.crossing(laps, b.chequered_ms - 1, true), "Finish not counted")
		check(b.position == 1 and b.order[0] == b.player, "Wrong race winner")
		check(b.recorded[0].number == (16 if laps == 53 else 81), "Original order changed")
		b.setup(cars, laps)
		b.crossing(laps, b.chequered_ms, true)
		check(b.position == 2, "Awarded a tie to the player")
	b.setup(cars, 3)
	check(not b.crossing(2, 330000, false), "Shortened a three-lap challenge")
	check(b.invalid_laps == 1 and not b.player.done, "Invalid lap handling")
	b.setup(cars, 53)
	check(b.recorded[9].number == 20 and b.recorded[12].number == 3, "Classified penalties")
	check(b.recorded[19].retired and b.recorded[19].laps == 7, "Unclassified driver")
	check(b.field[81].score_ms - b.field[16].score_ms == 2664, "Classified gap")
	check(not b.crossing(51, b.chequered_ms - 1, true), "Early chequered flag")
	check(b.crossing(52, 4493000, true) and b.position == 13, "Lapped position")
	b.setup(cars, 53)
	check(b.crossing(46, 4550000, true) and b.position == 19, "Behind six lapped cars")
	b.setup(cars, 53)
	check(b.crossing(53, 4548700, true) and b.position == 9, "Penalty-adjusted finish")


func test_clock():
	var b := Standings.new(track)
	var api := TestClient.new(b)
	var feed := RaceClock.new(api, b)
	feed.open()
	check(api.active and not feed.prepare(0.), "Started the car while loading")
	api.window(0, false, 10)
	check(not feed.prepare(0.), "Accepted the replay's default 10× speed")
	check(api.commands.pop_back() == {"action": "speed", "speed": 1}, "Missing 1× command")
	api.window(0, false, 1, 0)
	check(not feed.prepare(0.), "Announced readiness without coverage")
	api.window(0, false)
	check(feed.prepare(0.), "Grid unavailable")
	feed.begin()
	check(api.commands.pop_back() == {"action": "play"}, "Playback did not start")
	check(feed.allowance(0., 0., .05) == 0. and not feed.interruption, "Used previous epoch")
	api.window(0, true)
	api.motion.coverage = -1
	check(feed.allowance(0., 0., .05) == 0. and not feed.interruption, "No new window yet")
	api.motion.coverage = feed.origin + 3000.
	api.motion.anchor_ms = Time.get_ticks_msec() - 100
	check(is_equal_approx(feed.allowance(0., 0., .03), .03), "Caught up elapsed network time")
	var now := Time.get_ticks_msec()
	api.motion.anchor_ms = now - 10
	var step := feed.covered_time(api.motion, feed.origin, now, .004, .025)
	check(absf(step - .006) < .00001, "Advanced beyond covered ticks")
	api.motion.coverage = feed.origin + 5.
	check(feed.covered_time(api.motion, feed.origin, now, 0., .02) == 0., "Ran while buffering")
	check(not feed.interruption.is_empty(), "Empty buffer lacks a pause reason")
	feed.hold(1.23445)
	var seek: Dictionary = api.commands.pop_back()
	check(seek.action == "seek" and seek.time == feed.origin + 1234, "Pause drift")
	api.window(1234, false)
	check(feed.prepare(1.23445), "Reseek did not align")
	feed.begin()
	api.window(1234, true)
	api.motion.anchor_ms = Time.get_ticks_msec() - 50
	check(feed.allowance(1.23445, 0., .025) == .025, "Failed resume")
	api.window(2200, true)
	check(feed.allowance(1.3, 0., .025) == 0. and feed.interruption, "Accepted unexpected seek")
	api.generation += 1
	check(feed.allowance(1.3, 0., .025) == 0. and feed.interruption, "Lost reconnect pause")
	api.window(api.last, false, 1, 0)
	feed.generation = api.generation
	var end := api.last * .001
	check(feed.allowance(end - .012, 0., .025) == .025, "Stuck at the final timestamp")
	feed.hold(end - .012)
	api.window(api.last - 12, false)
	check(feed.prepare(end - .012), "Cannot pause in last milliseconds")
	feed.begin()
	api.window(api.last, false, 1, 0)
	check(feed.allowance(end - .012, 0., .025) == .025, "Automatic pause won resume race")
	api.motion.coverage = feed.origin + api.last - 15
	check(feed.allowance(end - .012, 0., .025) == 0., "Skipped the last recording window")
	feed.deadline = Time.get_ticks_msec() - 1
	check(feed.allowance(end - .012, 0., .025) == 0. and feed.interruption, "No final timeout")
	feed.drain()
	check(not api.active and feed.allowance(end, 0., .025) == .025, "Blocked after the field left")


func test_failure():
	var b := Standings.new(track)
	var api := TestClient.new(b)
	var feed := RaceClock.new(api, b)
	feed.open()
	api.window(0, false)
	api.motion.cars.erase(81)
	check(not feed.prepare(0.) and feed.error, "Accepted a partial field")
	feed.open()
	api.window(0, false, 1, 0)
	feed.prepare(0.)
	feed.deadline = Time.get_ticks_msec() - 1
	check(not feed.prepare(0.) and feed.error, "Missing window never timed out")
	feed.open()
	api.window(0, false)
	check(feed.prepare(0.) and not feed.error, "Retry did not clear the error")
	feed.begin()
	api.window(6000, true)
	check(feed.allowance(0., 0., .05) == 0. and feed.interruption, "Started on the wrong window")
