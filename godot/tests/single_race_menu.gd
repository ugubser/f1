extends "drive_wheel.gd"
## --drive Miami. Real menu entry points with a calibrated simulated wheel.
## Set F1_GP_CAPTURE to a folder and use a window to exercise click geometry.
const V = preload("res://venues.gd")
const Menu = preload("res://drive/start_menu.gd")
const Controls = preload("res://drive/controls.gd")
const Weather = preload("res://drive/racing/weather.gd")
const Tower = preload("res://drive/race_hud.gd")
const CarSpec = Menu.SingleRace.CarSpec
const DOWN := 4
const UP := 5
const PIT := 7
const CONFIRM := 12
const BACK := 13


func inspect(label: String):
	if not capture:
		return
	await process_frame
	await shot(label)
	var panel = drive.panel
	var bounds := Rect2(Vector2.ZERO, panel.size)
	var unseen: Array = panel.buttons.keys()
	while unseen:
		var action: String = unseen.pop_back()
		var rect: Rect2 = panel.buttons[action]
		check(bounds.encloses(rect), label + " unreachable " + action)
		for other in unseen:
			if rect.intersects(panel.buttons[other]):
				check(false, label + " overlap " + action + " " + other)
	if drive.menu.opened:
		for action in drive.menu.actions:
			check(panel.buttons.has("start/" + action), "Hidden menu action " + action)


func check_menu():
	var menu: Menu = drive.menu
	check(menu.page == "home" and menu.focus == "single", "Default page")
	check("campaign" in menu.actions and menu.draft.years() == [2024], "Unreviewed content")
	check(menu.draft.events(2024).size() == 24 and menu.draft.events(2023).is_empty(), "Events")
	drive.resume()
	check(drive.paused and not drive.started, "Start bypassed")
	await inspect("01-start")
	await click("start/settings")
	await inspect("01-settings")
	var original: int = viewer.profile
	var aids: int = c.steering_help
	await click("start/setting/quality/2")
	check(viewer.profile == 2, "Graphics")
	await click("start/setting/quality/%d" % original)
	await click("start/setting/sound/0")
	check(not drive.sound.muted, "Sound")
	key(KEY_RIGHT)
	check(drive.sound.muted, "Mute")
	await click("start/setting/steering_help/1")
	check(c.steering_help == 1, "Driver aid")
	await click("start/setting/steering_help/%d" % aids)
	key(KEY_ESCAPE)
	check(menu.focus == "settings", "Settings focus")
	key(KEY_DOWN)
	key(KEY_ENTER)
	check(menu.page == "single" and menu.draft.laps == 10, "Default Single Race")
	check(menu.draft.performance == CarSpec.Mode.TEAMS, "Default teams")
	await click("start/year")
	await inspect("02-year")
	key(KEY_ESCAPE)
	await click("start/value/driver")
	await inspect("03-drivers")
	check(menu.actions.size() == 21 and menu.focus == "pick/16", "Starting order")
	key(KEY_RIGHT)
	check(menu.focus == "pick/10", "Second column")
	key(KEY_LEFT)
	check(menu.focus == "pick/16", "First column")
	await click("start/pick/2")
	await click("start/circuit")
	await inspect("04-circuits")
	check(
		(
			menu.actions.size() == 25
			and menu.actions[0] == "pick/9472"
			and menu.actions[23] == "pick/9662"
		),
		"2024 circuit order"
	)
	for i in 4:
		key(KEY_RIGHT)
		check(menu.focus == menu.actions[(5 + 6 * (i + 1)) % 24], "Circuit column")
	key(KEY_LEFT)
	check(menu.focus == "pick/9662", "Previous circuit column")
	key(KEY_RIGHT)
	await click("start/pick/%d" % V.BAKU)
	check(menu.draft.number == 0 and not menu.actions.has("grid"), "Substitute chosen for player")
	check(menu.draft.code == "SAR" and drive.track.id == V.MIAMI, "Draft leaked into session")
	await inspect("05-absent")
	await click("start/performance")
	await inspect("05-no-car")
	key(KEY_ESCAPE)
	drive.action("start/grid")
	check(drive.menu.opened and not drive.event_race, "Skipped driver choice")
	await click("start/choose")
	check("pick/50" in menu.actions and "pick/20" not in menu.actions, "Bearman missing")
	await inspect("06-baku")
	await click("start/pick/50")
	await click("start/inc/distance")
	check(menu.draft.laps == 51, "Full distance")
	await click("start/circuit")
	await click("start/pick/%d" % V.MIAMI)
	check(not menu.draft.number and menu.draft.laps == 57, "Full category lost")
	key(KEY_DOWN)
	key(KEY_LEFT)
	check(menu.draft.number == 3, "Cannot cycle back from absent driver")
	await click("start/value/driver")
	await click("start/pick/4")
	await click("start/dec/distance")
	await inspect("07-norris")
	await click("start/value/performance")
	await inspect("07-performance")
	key(KEY_DOWN)
	key(KEY_ENTER)
	check(menu.draft.performance == CarSpec.Mode.EQUAL, "Keyboard equal cars")
	await inspect("07-equal")
	key(KEY_RIGHT)
	check(menu.draft.performance == CarSpec.Mode.TEAMS, "Cycle to teams")
	await click("start/distance")
	await inspect("07-distance")
	key(KEY_ESCAPE)
	await click("start/pace")
	await inspect("07-pace")
	key(KEY_ESCAPE)
	await click("start/inc/pace")
	await click("start/value/rules")
	await inspect("07-rules")
	await click("start/pick/2")
	await click("start/weather")
	await inspect("07-weather")
	await click("start/pick/1")
	check(menu.draft.pace == 1 and menu.draft.rules == 2, "Race options")
	await click("start/grid")
	check(drive.interactive and not menu.opened and drive.paused, "Review grid")
	var sim = drive.interactive.sim
	check(sim.board.distance == 10 and sim.course.level == 1 and sim.rules == 2, "Settings")
	check(sim.preset == Weather.Mode.SHOWERS and sim.player.number == 4, "Player and weather")
	await click("start_set/SOFT")
	await click("next_set/HARD")
	await click("drill/1")
	drive.action("plan/3")
	await inspect("08-grid")
	await click("single_race")
	await click("start/warmup")
	check(not drive.event_race and drive.warmup and drive.number == 4, "Warm-up driver")
	check(
		drive.car.tune.mode == CarSpec.Mode.TEAMS and drive.car.tune.chassis == "4-81",
		"Warm-up performance"
	)
	await inspect("09-warm-up")
	key(KEY_ENTER)
	drive.advance(.1, Vector3.UP, false)
	check(drive.started and not drive.paused and drive.car.speed > 0., "Warm-up did not start")
	key(KEY_SPACE)
	key(KEY_P)
	check(drive.paused and not drive.started and not drive.warmup, "Return to grid")
	sim = drive.interactive.sim
	check(sim.player.number == 4 and sim.board.position == 5, "Warm-up grid")
	check(sim.player.compound == "SOFT" and sim.pit.next_tyre == "HARD", "Warm-up strategy")
	check(sim.control.drill == 1 and sim.pit.requested == 3 and sim.preset == 1, "Stop or drill")
	check(sim.tick == 0 and drive.car.speed == 0. and drive.car.running_time == 0., "Stale clock")
	await click("edit_driver")
	await click("start/pick/81")
	key(KEY_F3)
	check(drive.number == 4 and sim.pit.requested == 3 and not menu.opened, "Cancel mutated race")
	drive.action("weather/0")
	check(not drive.interactive.weather_view, "Dry grid")
	key(KEY_ENTER)
	for i in 60:
		drive.advance(.1, Vector3.UP, false)
	key(KEY_F3)
	check(drive.paused and menu.opened and menu.editing, "Start from a race")
	var tick: int = sim.tick
	await click("start/single")
	await click("start/driver")
	await click("start/pick/81")
	await click("start/grid")
	check(menu.page == "confirm" and menu.focus == "back", "Missing confirmation")
	await inspect("10-confirm")
	key(KEY_ENTER)
	key(KEY_F3)
	check(drive.number == 4 and drive.interactive.sim == sim and sim.tick == tick, "Run lost")
	drive.action("start")
	drive.action("start/solo")
	check(menu.page == "confirm", "Mode change lost race")
	key(KEY_DOWN)
	key(KEY_ENTER)
	check(not drive.event_race and drive.number == 16 and not drive.started, "Practice switch")
	check(not drive.car.tune.chassis and drive.car.wake == 0., "Team setup leaked to practice")
	# Exercise the completion of an in-progress wheel check without trying
	# to launch the Mac helper or submitting USB commands on this machine.
	drive.dashboard.base.child = {"pending_test": true}
	drive.open_start()
	check(not menu.opened and drive.pending_start, "Hid wheel status")
	drive.dashboard.base.child.clear()
	frames()
	check(menu.opened and not drive.pending_start, "USB launch skipped Start")
	key(KEY_F3)


func check_wheel():
	c.select(ID, true)
	c.name = "Thrustmaster TS-XW Racer"
	idle()
	frames()
	await learn()
	if not c.ready():
		return
	await bind()
	check(not c.assign("down_button", DOWN) and not c.assign("up_button", UP), "Paddle mapping")
	var before: Dictionary = c.binding.save()
	var dash = drive.dashboard
	var menu: Menu = drive.menu
	tap(PIT)
	check(menu.page == "home", "Wheel Start shortcut")
	tap(DOWN)
	tap(CONFIRM)
	check(menu.page == "settings" and menu.focus == "controls", "Wheel settings")
	tap(BACK)
	tap(UP)
	tap(CONFIRM)
	check(menu.page == "single" and menu.focus == "grid", "Select Single Race")
	tap(UP, ID - 1)
	check(menu.focus == "grid", "Wrong controller took over")
	press(DOWN, true)
	press(DOWN, true)
	check(menu.focus == "performance", "Held paddle repeated")
	press(DOWN, false)
	tap(CONFIRM)
	await inspect("11-wheel-comparison")
	tap(UP)
	tap(CONFIRM)
	check(menu.draft.performance == CarSpec.Mode.EQUAL, "Wheel equal cars")
	tap(DOWN)
	tap(CONFIRM)
	tap(UP)
	tap(BACK)
	check(menu.page == "single" and not menu.draft.weather, "Back applied weather")
	# Only the wheel from here to the Baku pit lane.
	for i in 5:
		tap(DOWN)
	check(menu.focus == "circuit", "Wheel circuit field")
	tap(CONFIRM)
	for i in 11:
		tap(UP)
	tap(CONFIRM)
	check(menu.draft.roster.id == V.BAKU, "Wheel circuit choice")
	tap(UP)
	tap(CONFIRM)
	for i in 3:
		tap(DOWN)
	check(menu.focus == "pick/44", "Wheel pit selection")
	tap(CONFIRM)
	await inspect("11-wheel")
	for i in 6:
		tap(UP)
	check(menu.focus == "grid", "Grid not reachable")
	tap(CONFIRM)
	drive = viewer.drive
	await process_frame
	check(drive.track.id == V.BAKU and drive.number == 44, "Cross-circuit selection")
	check(
		drive.controls == c and c.binding.save() == before and drive.dashboard == dash, "Lost wheel"
	)
	check(drive.paused and not drive.started and drive.interactive.sim.pit.launching, "Pit review")
	check(drive.car.tune.mode == CarSpec.Mode.EQUAL, "Lost performance on circuit change")
	await inspect("12-pit-grid")
	tap(CONFIRM)
	frames(345)
	check(not drive.paused and drive.interactive.board.player.queued, "Early release")
	var board = drive.interactive.board
	check(Tower.difference(board.order[0], board.player, drive.track.length) == "—", "Pit gap")
	check(Tower.difference(board.order.back(), board.player, drive.track.length) == "PIT", "Queue")
	await inspect("13-queue")
	tap(CONFIRM)
	tap(PIT)
	tap(DOWN)
	tap(BACK)
	check(drive.paused and not drive.menu.opened and drive.number == 44, "Resume bypass")
	# A small finish fixture isolates wheel routing. single_race_finish.gd
	# exercises these same buttons after actually crossing the line.
	var event = drive.interactive
	for row in board.order:
		row.ruling.compulsory = false
		row.queued = false
		for lap in range(1, board.distance + 1):
			board.crossing(row, lap, 100000 * lap + row.number)
	board.rank()
	var locked: int = board.player.score_ms
	press(UP, true)
	press(UP, true)
	press(UP, false)
	check(event.report == event.Report.BEST_LAPS, "Paddle repeated at finish")
	tap(DOWN)
	check(event.decisions, "Stewards paddle")
	tap(DOWN)
	check(event.report == event.Report.ORDER, "Results paddle")
	tap(CONFIRM)
	check(event.finished and board.player.score_ms == locked, "Wheel discarded result")
	tap(PIT)
	check(drive.menu.opened and not drive.menu.editing, "Wheel to Start after result")
	tap(BACK)
	c.select(-1)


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
	await check_menu()
	await check_wheel()
	check(not viewer.race.api.active and viewer.race.api.generation == 0, "Replay opened")
	viewer.queue_free()
	await process_frame
	await process_frame
	print("Single Race navigation • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))
