extends "single_race_menu.gd"
## --drive Monza. One route through real click targets at any supported
## resolution, plus a paddle-only route using the calibrated test wheel.
const Campaign = preload("res://drive/campaign/menu.gd")
const Saves = Campaign.Saves


func run():
	if ID in Input.get_connected_joypads():
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	drive = viewer.drive
	if not drive or drive.track.id != V.MONZA:
		push_error("Run with -- --drive Monza")
		quit(1)
		return
	drive._notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
	c = drive.controls
	c.select(-1)
	drive.sound.muted = true
	await process_frame
	await check_campaign()
	if not failures:
		await campaign_wheel()
	check(
		not viewer.race.api.active and viewer.race.api.generation == 0, "Campaign opened a replay"
	)
	viewer.queue_free()
	await process_frame
	await process_frame
	print("Campaign navigation • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))


func check_campaign():
	var menu: Menu = drive.menu
	var store: Saves = drive.campaigns
	var page := menu.campaign
	var original = drive
	await inspect("01-start")
	await click("start/campaign")
	check(page.screen == "new" and page.slot == 0 and store.latest() == -1, "First campaign")
	await inspect("02-setup")
	await click("start/value/driver")
	await inspect("03-drivers")
	check(menu.actions.size() == 26 and menu.focus == "pick/16", "All 25 seats")
	key(KEY_RIGHT)
	check(menu.focus != "pick/16", "Right column")
	key(KEY_LEFT)
	check(menu.focus == "pick/16", "Left column")
	await click("start/pick/43")
	check(menu.draft.number == 43 and not menu.draft.roster.drivers.has(2), "Seat preview")
	check(menu.draft.roster.number_for("COL") == 43, "No season car")
	check(
		store.calendar.events[0].drivers.has(2) and not store.calendar.events[0].drivers.has(43),
		"Altered Bahrain"
	)
	check(
		drive == original and drive.number == 16 and drive.track.id == V.MONZA,
		"Preview changed circuit"
	)
	await inspect("04-reserve")
	for field in ["distance", "pace", "rules", "weather", "performance"]:
		await click("start/" + field)
		await inspect("05-" + field)
		key(KEY_ESCAPE)
		check(menu.focus == field, "Focus from " + field)
		await click("start/inc/" + field)
		await click("start/dec/" + field)
	await click("start/performance")
	await click("start/pick/1")
	check(page.draft.performance == 1 and menu.draft.performance == 1, "Equal season draft")
	await click("start/dec/weather")
	check(page.draft.weather == 5, "Mixed season")
	await click("start/value/pace")
	await click("start/pick/1")
	await click("start/rules")
	await click("start/pick/2")
	await click("start/create")
	check(store.slots[0] and page.screen == "hub" and menu.focus == "grid", "Save new season")
	if not store.slots[0]:
		return
	var first := store.slots[0]
	check(
		first.player == 43 and first.pace == 1 and first.rules == 2 and first.weather == 5,
		"Settings"
	)
	check(first.performance == 1, "Saved equal cars")
	check(first.next == 0 and first.table.drivers[43].points == 0, "Unplayed points")
	await inspect("06-overview")
	for i in range(1, 4):
		await click("start/later")
		check(page.offset == 6 * i and page.end == 6 * (i + 1), "Calendar page")
		await inspect("06-page-%d" % (i + 1))
	key(KEY_RIGHT)
	check(not page.offset and page.season.next == 0, "Calendar wraparound")
	key(KEY_LEFT)
	check(page.offset == 18, "Previous page")
	await click("start/later")
	await click("start/drivers")
	await inspect("07-drivers")
	await click("start/scoring")
	await inspect("07-points")
	key(KEY_ESCAPE)
	check(page.screen == "drivers" and menu.focus == "scoring", "Score guide back")
	key(KEY_RIGHT)
	await inspect("08-teams")
	key(KEY_ENTER)
	check(page.screen == "hub" and menu.focus == "teams", "Standings back")
	await click("start/back")
	await inspect("09-saves")
	await click("start/replace/0")
	await click("start/create")
	check(page.screen == "replace" and menu.focus == "back", "Replacement not protected")
	await inspect("10-replace")
	key(KEY_ENTER)
	check(page.screen == "new" and store.slots[0] == first, "Replacement not cancelled")
	key(KEY_ESCAPE)
	await click("start/slot/1")
	await click("start/create")
	await click("start/back")
	await click("start/replace/1")
	await click("start/driver")
	await click("start/pick/4")
	await click("start/create")
	await click("start/overwrite")
	check(
		store.slots[1].player == 4 and store.latest() == 1 and store.slots[0] == first, "Wrong slot"
	)
	await click("start/back")
	await click("start/slot/0")
	var dash = drive.dashboard
	await click("start/warmup")
	drive = viewer.drive
	await process_frame
	check(
		drive.track.id == V.BAHRAIN and drive.number == 43 and drive.warmup,
		"Cross-circuit practice"
	)
	check(
		drive.championship == first and drive.dashboard == dash and drive.controls == c,
		"Session transfer"
	)
	check(drive.car.tune.mode == 1, "New circuit warm-up performance")
	await inspect("11-warmup")
	key(KEY_BRACKETLEFT)
	key(KEY_ENTER)
	frames(25)
	key(KEY_ESCAPE)
	check(drive.started and drive.paused and not first.next, "Warm-up counted")
	key(KEY_P)
	check(drive.interactive and drive.round_index == 0 and not drive.started, "Grid after warm-up")
	var sim = drive.interactive.sim
	check(sim.player.number == 43 and sim.course.track.roster.drivers.has(43), "Wrong driver")
	check(not sim.course.track.roster.drivers.has(2) and sim.rivals.size() == 19, "Duplicate seat")
	check(drive.track.event_roster.drivers.has(2), "Recorded roster changed")
	check(sim.performance == 1 and sim.car.tune.mode == 1, "Campaign performance on grid")
	await inspect("12-grid")
	for option in [
		"edit_driver",
		"single_race",
		"rules/0",
		"pace/0",
		"distance/1",
		"weather/2",
		"drill/2",
		"tracks/more",
		"circuit/9590",
		"gp",
		"trial",
		"solo"
	]:
		drive.action(option)
	key(KEY_BRACKETRIGHT)
	check(
		not drive.menu.opened and drive.track.id == V.BAHRAIN and drive.interactive.sim == sim,
		"Changed round"
	)
	check(
		(
			sim.preset == 0
			and sim.course.level == 1
			and sim.rules == 2
			and sim.control.drill == 0
			and sim.board.distance == 10
		),
		"Changed season settings"
	)
	await click("start_set/SOFT")
	var stop: int = sim.pit.suggested_lap()
	await click("plan/%d" % stop)
	check(sim.start_tyre == "SOFT" and sim.pit.requested == stop, "Strategy should remain editable")
	key(KEY_ENTER)
	frames(346)
	key(KEY_ESCAPE)
	check(drive.started and drive.paused, "Pause a live round")
	var tick: int = sim.tick
	key(KEY_ESCAPE)
	menu = drive.menu
	page = menu.campaign
	check(
		page.screen == "hub" and page.active(drive) and "warmup" not in menu.actions, "Active race"
	)
	await inspect("13-live")
	key(KEY_ENTER)
	check(
		not menu.opened and drive.paused and sim.tick == tick,
		"Ended live round or automatically resumed"
	)
	key(KEY_F3)
	await click("start/campaign")
	check("replace/0" not in menu.actions, "Overwrite active season")
	await click("start/slot/1")
	await click("start/grid")
	check(page.screen == "leave" and menu.focus == "back", "No abandonment check")
	await inspect("14-confirm")
	key(KEY_ENTER)
	check(page.screen == "hub" and drive.interactive.sim == sim, "Cancelled switch ended race")
	key(KEY_F3)
	key(KEY_F3)
	check(menu.draft.number == 43, "Start lost campaign car preview")
	await click("start/single")
	check(
		menu.draft.roster.drivers.has(2) and not menu.draft.roster.drivers.has(43),
		"Single Race inherited a substitute"
	)
	await click("start/grid")
	key(KEY_DOWN)
	key(KEY_ENTER)
	check(
		drive.track.roster == drive.track.event_roster and not drive.championship,
		"Original roster lost"
	)
	check(store.slots[0] == first and not first.next, "Unfinished race advanced")
	key(KEY_F3)
	await click("start/campaign")
	await click("start/slot/0")
	key(KEY_ENTER)
	check(
		drive.championship == first and drive.number == 43 and drive.interactive.sim.tick == 0,
		"Abandoned round not resumable"
	)
	key(KEY_F3)
	await click("start/solo")
	check(
		not drive.championship and not drive.interactive and drive.track.roster.drivers.has(2),
		"Practice isolation"
	)


func campaign_wheel():
	c.select(ID, true)
	c.name = "Thrustmaster TS-XW Racer"
	idle()
	frames()
	await learn()
	if not c.ready():
		return
	await bind()
	check(not c.assign("down_button", DOWN) and not c.assign("up_button", UP), "Wheel mapping")
	var before: Dictionary = c.binding.save()
	tap(PIT)
	tap(UP)
	tap(CONFIRM)
	var menu: Menu = drive.menu
	check(menu.campaign.screen == "slots" and menu.focus == "slot/1", "Latest via wheel")
	tap(CONFIRM)
	check(menu.campaign.screen == "hub" and menu.focus == "grid", "Wheel overview")
	tap(UP, ID - 1)
	check(menu.focus == "grid", "Other device changed selection")
	tap(UP)
	tap(UP)
	tap(CONFIRM)
	check(menu.campaign.screen == "drivers", "Paddles to standings")
	tap(BACK)
	tap(UP)
	tap(UP)
	tap(CONFIRM)
	check(menu.campaign.offset == 18, "Wheel calendar back")
	tap(UP)
	tap(CONFIRM)
	check(menu.campaign.offset == 0, "Wheel calendar forward")
	for i in 3:
		tap(DOWN)
	tap(DOWN)
	tap(CONFIRM)
	check(drive.warmup and drive.number == 4 and drive.championship.slot == 1, "Paddles to warm-up")
	tap(PIT)
	check(drive.interactive and drive.number == 4 and c.binding.save() == before, "Paddles to grid")
	await inspect("15-wheel")
	tap(CONFIRM)
	frames(330)
	tap(CONFIRM)
	check(drive.started and drive.paused, "Wheel start and pause")
	var dash = drive.dashboard
	# Isolate mapped buttons at the flag. campaign_finish.gd separately
	# runs all 24 rounds through the last tick of the simulation.
	complete_grid()
	var store: Saves = drive.campaigns
	var saved := store.slots[1]
	check(saved.next == 1 and saved.player == 4 and drive.finished, "No save at flag")
	tap(UP)
	check(drive.interactive.report == drive.interactive.Report.BEST_LAPS, "Wheel best laps")
	tap(DOWN)
	check(drive.interactive.decisions, "Wheel stewards")
	tap(CONFIRM)
	check(
		menu.campaign.screen == "hub" and menu.focus == "grid" and menu.opened,
		"Wheel to next round"
	)
	tap(UP)
	tap(UP)
	tap(CONFIRM)
	check(menu.campaign.screen == "drivers", "Standings on wheel")
	tap(BACK)
	tap(DOWN)
	tap(DOWN)
	tap(CONFIRM)
	drive = viewer.drive
	await process_frame
	check(
		drive.track.id == V.JEDDAH and drive.round_index == 1 and drive.championship == saved,
		"Wheel to Jeddah"
	)
	check(
		drive.dashboard == dash and drive.controls == c and c.binding.save() == before,
		"Wheel changed on new round"
	)
	idle()
	frames()
	tap(CONFIRM)
	frames(340)
	tap(CONFIRM)
	check(drive.paused and drive.started, "Second round start")
	complete_grid()
	check(store.slots[1].next == 2 and drive.finished, "Second result")
	c.select(-1)
	key(KEY_ESCAPE)
	check(drive.menu.opened and drive.menu.campaign.screen == "hub", "Return from results")
	key(KEY_F3)
	key(KEY_F3)
	await click("start/tour")
	await process_frame
	check(
		not viewer.drive and viewer.campaigns.slots[1].next == 2,
		"Return to Tour from campaign results"
	)
	key(KEY_F3)
	drive = viewer.drive
	await process_frame
	check(drive and drive.menu.opened and drive.campaigns == store, "Campaign missing after Tour")


func complete_grid():
	var board = drive.interactive.board
	for row in board.order:
		row.ruling.compulsory = false
		row.queued = false
		for lap in range(1, board.distance + 1):
			board.crossing(row, lap, 100000 * lap + row.number)
	board.rank()
	drive.update(STEP)
