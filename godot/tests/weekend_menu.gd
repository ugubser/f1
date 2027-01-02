extends "campaign_menu.gd"
## --drive Miami. Exercise the garage, flying laps, elimination, pit
## queue, safety interlocks and both dashboards with a virtual wheel.
## No helper is started and no display or wheel is contacted.
const USB = preload("res://sf1000/usb.gd")
const Wifi = preload("res://sf1000/display.gd")
const Feedback = preload("res://sf1000/race_usb.gd")
var cable := USB.new()
var wifi := Wifi.new()


func run():
	if ID in Input.get_connected_joypads():
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	drive = viewer.drive
	if not drive or drive.track.id != V.MIAMI:
		push_error("Run with -- --drive Miami")
		quit(1)
		return
	drive._notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
	c = drive.controls
	c.select(-1)
	drive.sound.muted = true
	await process_frame
	await single_weekend()
	if not failures:
		await wheel_weekend()
	check(not viewer.race.api.active and not viewer.race.api.generation, "Weekend contacted replay")
	viewer.queue_free()
	await process_frame
	await process_frame
	print("Weekend controls • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))


func single_weekend():
	var menu: Menu = drive.menu
	var original: Dictionary = drive.track.event_roster.drivers.duplicate(true)
	await click("start/single")
	await click("start/driver")
	await click("start/pick/23")
	await inspect("01-single")
	await click("start/weekend")
	check(menu.page == "weekend" and not menu.weekend.season, "Standalone weekend")
	await inspect("02-standalone")
	await click("start/skip")
	await click("start/commit")
	await click("start/grid")
	await click("start/commit")
	key(KEY_ESCAPE)
	check(menu.page == "single", "Back from the grid")
	key(KEY_ENTER)
	check(
		menu.weekend.meeting.stage == "Sprint" and menu.weekend.meeting.grids.Sprint.event,
		"Lost grid before launch"
	)
	await click("start/reset")
	await click("start/commit")
	await lap_book()
	await click("start/launch")
	check(drive.timing and drive.number == 23 and not drive.championship, "Single practice")
	await inspect("03-ready")
	key(KEY_ESCAPE)
	await click("start/skip")
	key(KEY_DOWN)
	key(KEY_ENTER)
	check(menu.weekend.meeting.stage == "SQ1", "Skipped practice")
	key(KEY_F3)
	check(drive.timing.stage == "SQ1", "Previous setup accessible")
	key(KEY_ENTER)
	frames(270)
	check(drive.started and not drive.paused and drive.aids_locked, "Timed setup")
	for s in [
		"pace/1",
		"steering_help/0",
		"weather/3",
		"rules/2",
		"solo",
		"circuit/9590",
		"single_race",
		"choose",
		"distance/3"
	]:
		drive.action(s)
	check(
		(
			drive.timing.stage == "SQ1"
			and not drive.choosing
			and drive.track.id == V.MIAMI
			and drive.weekend.pace == 0
			and drive.weekend.weather == 0
			and drive.weekend.rules == 1
		),
		"Session changes"
	)
	key(KEY_ESCAPE)
	var elapsed: float = drive.car.running_time
	frames(25)
	check(drive.paused and elapsed == drive.car.running_time, "Clock kept running while paused")
	key(KEY_ESCAPE)
	check(
		menu.page == "weekend" and not "end" in menu.actions and not "grid" in menu.actions,
		"Live skip"
	)
	check(
		(
			menu.weekend.time_left(drive) == drive.timing.left(drive.car)
			and menu.weekend.time_left(drive) < drive.weekend.remaining
		),
		"Schedule clock on pause"
	)
	await inspect("04-paused")
	await click("start/abandon")
	await inspect("05-abandon")
	key(KEY_ESCAPE)
	check(menu.weekend.meeting.current.runs == 0, "Cancelled abandon")
	await click("start/abandon")
	await click("start/commit")
	check(
		(
			drive.finished
			and drive.posted
			and drive.weekend.current.runs == 1
			and drive.weekend.current.cause == 5
		),
		"Abandon"
	)
	await inspect("06-abandoned")
	key(KEY_ENTER)
	check(
		not "grid" in menu.actions and drive.weekend.remaining < 720000, "Lost time or grid bypass"
	)
	await click("start/laps")
	await inspect("06-no-laps")
	key(KEY_ESCAPE)
	await click("start/end")
	await inspect("07-no-time")
	await click("start/commit")
	check(
		(
			drive.weekend.stage == "Sprint"
			and drive.weekend.reports.SQ2.auto
			and drive.weekend.reports.SQ3.auto
		),
		"Elimination"
	)
	await inspect("08-eliminated")
	await click("start/stage/SQ2")
	await inspect("09-rivals")
	key(KEY_ESCAPE)
	await click("start/view_grid")
	check(menu.weekend.screen == "order", "Starting grid shortcut")
	key(KEY_ESCAPE)
	await click("start/stage/Sprint")
	await inspect("10-order")
	key(KEY_ESCAPE)
	await click("start/launch")
	var race = drive.interactive
	check(
		race and race.sim.sprint and race.sim.pit.launching and race.board.distance == 3,
		"Pit start"
	)
	await inspect("11-sprint-garage")
	drive.action("distance/10")
	drive.action("weather/1")
	check(race.board.distance == 3 and not race.sim.preset, "Altered Sprint")
	key(KEY_ENTER)
	frames(400)
	check(race.sim.pit.launching and race.board.player.queued, "No pit hold")
	key(KEY_ESCAPE)
	key(KEY_F3)
	await click("start/single")
	await click("start/driver")
	await click("start/pick/4")
	await click("start/weekend")
	await click("start/launch")
	check(menu.weekend.screen == "confirm" and menu.focus == "back", "Unconfirmed exit")
	await inspect("12-leave")
	key(KEY_ESCAPE)
	key(KEY_F3)
	check(drive.interactive == race and drive.number == 23, "Lost active Sprint")
	complete_grid()
	check(drive.finished and drive.weekend.sprint and drive.weekend.stage == "Q1", "Single Sprint")
	key(KEY_ENTER)
	await click("start/grid")
	await click("start/commit")
	check(drive.weekend.stage == "GP" and drive.weekend.grids.GP.event, "Event grid")
	await click("start/launch")
	check(
		(
			drive.interactive
			and not drive.interactive.sim.sprint
			and not drive.interactive.sim.pit.launching
		),
		"Sunday setup"
	)
	check(
		drive.interactive.board.distance == 10 and drive.interactive.board.player.ruling.compulsory,
		"GP tyre rule"
	)
	complete_grid()
	key(KEY_ENTER)
	check(
		drive.finished and not drive.weekend.stage and not drive.campaigns.slots[0],
		"Standalone posted to campaign"
	)
	await inspect("13-complete")
	await click("start/done")
	check(
		menu.page == "single" and menu.draft.roster == drive.track.event_roster, "Single Race reset"
	)
	check(drive.track.event_roster.drivers == original, "Mutated event grid")
	await click("start/back")
	await click("start/solo")
	check(
		(
			not drive.weekend
			and not drive.interactive
			and not drive.timing
			and drive.car.tyres.condition == 1.
		),
		"Leaked weekend settings"
	)


func lap_book():
	# Populate a disposable FP1 with enough attempts for three pages.
	var menu: Menu = drive.menu
	var desk = menu.weekend
	var w = desk.meeting
	for i in 18:
		var splits := [40500 + 10 * i, 81000 - i * 25, 116000 - i * 25]
		var cause := 0
		if i % 4 == 1:
			splits.clear()
			cause = 1
		check(
			w.accept(
				{
					"kind": "run",
					"stage": "FP1",
					"elapsed": 118000,
					"cause": cause,
					"splits": splits,
					"flying": true
				}
			),
			"Test lap"
		)
	desk.hub(menu, drive)
	check(
		w.current.best[2] == 115600 and w.current.sectors == [40500, 39940, 35000],
		"Combined sectors"
	)
	check(menu.focus == "end", "Default to continuing after practice")
	await click("start/laps")
	await inspect("02-newest")
	check(desk.offset == 0 and not "newer" in menu.actions, "First page")
	await click("start/older")
	await inspect("02-intermediate")
	check(desk.offset == desk.PER_PAGE and menu.focus == "older", "Middle page")
	key(KEY_ENTER)
	await inspect("02-oldest")
	check(desk.offset == 2 * desk.PER_PAGE and not "older" in menu.actions, "Last page")
	await click("start/newer")
	check(desk.offset == desk.PER_PAGE, "Page back")
	await click("start/times")
	check(desk.screen == "times", "Switch to timing")
	await click("start/laps")
	check(desk.offset == 0, "Remembered page across sheets")
	key(KEY_ESCAPE)
	check(desk.screen == "times" and menu.focus == "laps", "Go back to timing")
	key(KEY_ESCAPE)
	await click("start/reset")
	await click("start/commit")
	check(not desk.meeting.log and not "laps" in menu.actions, "Kept old attempts")


func pointer(target: String):
	var menu: Menu = drive.menu
	for i in menu.actions.size():
		if target == menu.focus:
			tap(CONFIRM)
			return
		tap(UP)
	check(false, "Wheel cannot reach " + target)


func wheel_weekend():
	c.select(ID, true)
	c.name = "Thrustmaster TS-XW Racer"
	idle()
	frames()
	await learn()
	if not c.ready():
		return
	await bind()
	check(not c.assign("down_button", DOWN) and not c.assign("up_button", UP), "Paddles")
	var before: Dictionary = c.binding.save()
	var menu: Menu = drive.menu
	tap(PIT)
	# Exercise the original Miami Sprint and its saved transition to Monaco.
	# Full calendar transitions are checked by weekend_season.gd.
	drive.campaigns.calendar = preload("res://drive/campaign/calendar.gd").new(true)
	pointer("campaign")
	pointer("weekends")
	pointer("pick/1")
	pointer("performance")
	pointer("pick/1")
	check(menu.campaign.draft.performance == CarSpec.Mode.EQUAL, "Wheel performance selection")
	pointer("create")
	pointer("grid")
	check(menu.page == "weekend" and menu.focus == "launch", "Wheel weekend start")
	await inspect("14-wheel")
	pointer("skip")
	pointer("commit")
	check(menu.weekend.meeting.stage == "SQ1", "Wheel to SQ1")
	pointer("launch")
	check(drive.timing and drive.paused and not Feedback.on_track(drive), "Wheel in garage")
	check(drive.car.tune.mode == CarSpec.Mode.EQUAL, "Equal car in SQ1")
	axis(THROTTLE, -1.)
	frames()
	tap(CONFIRM)
	check(not drive.started and drive.paused, "Hot wheel start")
	idle()
	frames()
	tap(CONFIRM)
	check(drive.started and not drive.paused and not Feedback.rolling(drive), "Countdown force")
	axis(THROTTLE, -1.)
	frames(320)
	check(Feedback.rolling(drive), "No force after countdown")
	wifi.track_lap(drive)
	var packet := wifi.session(drive)
	check(
		(
			packet[Wifi.H + 6] == 5
			and packet.decode_u16(Wifi.H + 11) == 720
			and packet.decode_u16(Wifi.H + 9) < 720
		),
		"SQ clock"
	)
	cable.track_lap(drive)
	var raw: PackedByteArray = cable.packets(drive)[0]
	check(
		(
			raw[60] == 2
			and raw.decode_u16(14) == 1
			and raw.decode_u16(18) == 20
			and raw.decode_u16(16) == 0
		),
		"No prior lap"
	)
	tap(CONFIRM)
	check(drive.started and drive.paused, "Wheel did not pause")
	tap(PIT)
	check(menu.page == "weekend" and menu.focus == "launch", "Wheel schedule")
	tap(CONFIRM)
	check(drive.paused and not menu.opened, "Wheel resume bypass")
	idle()
	frames()
	tap(CONFIRM)
	axis(THROTTLE, -1.)
	for i in 1450:
		if drive.finished:
			break
		drive.update(.1)
	check(
		(
			drive.finished
			and drive.posted
			and drive.timing.report.valid
			and not Feedback.rolling(drive)
		),
		"Wheel flying lap"
	)
	if failures:
		return
	var previous: Array = drive.timing.report.best
	var rank: int = drive.timing.report.position
	idle()
	frames()
	tap(CONFIRM)
	check(menu.page == "weekend", "Wheel result")
	pointer("launch")
	tap(CONFIRM)
	axis(THROTTLE, -1.)
	for i in 720:
		if drive.car.lap.splits.size():
			break
		drive.update(.1)
	cable.track_lap(drive)
	raw = cable.packets(drive)[0]
	check(
		(
			raw.decode_u16(14) == 2
			and raw.decode_u16(16) == rank
			and raw.decode_u32(24) == previous[2]
		),
		"USB best and position"
	)
	check(raw.decode_s32(52) == drive.car.lap.splits[0] - previous[0], "USB timing gate")
	check(raw.decode_s16(72) == raw.decode_s32(52), "USB sector difference")
	wifi.track_lap(drive)
	packet = wifi.laps(drive)
	check(
		(
			packet[Wifi.H + 44] == rank
			and packet[Wifi.H + 45] == 2
			and packet[Wifi.H + 51] == 1
			and roundi(packet.decode_float(Wifi.H + 12) * 1000.) == previous[2]
		),
		"Wi-Fi timing"
	)
	await inspect("15-wheel-sector")
	tap(CONFIRM)
	idle()
	frames()
	tap(PIT)
	pointer("abandon")
	pointer("commit")
	tap(CONFIRM)
	check(
		menu.weekend.meeting.current.runs == 2 and menu.weekend.meeting.current.best == previous,
		"Retry lost best"
	)
	pointer("laps")
	check(menu.weekend.screen == "laps", "Wheel lap sheet")
	await inspect("15-wheel-laps")
	pointer("back")
	check(menu.weekend.screen == "hub", "Wheel return")
	pointer("end")
	check(menu.weekend.meeting.stage == "SQ2", "Wheel progress")
	pointer("launch")
	cable.track_lap(drive)
	raw = cable.packets(drive)[0]
	check(
		raw.decode_u32(24) == 0 and raw.decode_u16(18) == 15 and raw.decode_u16(14) == 1,
		"SQ2 reset"
	)
	tap(PIT)
	pointer("end")
	pointer("commit")
	check(drive.interactive and drive.interactive.sim.sprint, "Wheel to Sprint")
	check(drive.interactive.sim.performance == CarSpec.Mode.EQUAL, "Equal field in Sprint")
	pointer("launch")
	complete_grid()
	tap(CONFIRM)
	check(menu.weekend.meeting.stage == "Q1", "Wheel to Q1")
	pointer("launch")
	cable.track_lap(drive)
	raw = cable.packets(drive)[0]
	check(raw[60] == 1 and raw.decode_u16(18) == 20, "Q1 soft tyre")
	tap(PIT)
	pointer("grid")
	pointer("commit")
	pointer("launch")
	check(drive.interactive and not drive.interactive.sim.sprint, "Wheel to GP")
	check(drive.interactive.sim.performance == CarSpec.Mode.EQUAL, "Equal field on recorded grid")
	complete_grid()
	tap(CONFIRM)
	pointer("done")
	check(
		menu.page == "campaign" and menu.campaign.season.next == 1 and menu.focus == "grid",
		"Wheel completion"
	)
	var dashboard = drive.dashboard
	pointer("grid")
	pointer("launch")
	drive = viewer.drive
	await process_frame
	check(
		drive.timing and drive.timing.stage == "FP1" and drive.track.id == V.MONACO,
		"Wheel FP1 at Monaco"
	)
	check(
		drive.controls == c and c.binding.save() == before and drive.dashboard == dashboard,
		"Wheel binding transfer"
	)
	check(drive.car.tune.mode == CarSpec.Mode.EQUAL, "Equal field next weekend")
	await inspect("16-wheel-monaco")
