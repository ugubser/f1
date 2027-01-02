extends "street_racing.gd"
## Three laps with a first-lap stop or the default distance with --ten.
## Check results, race again and a new driver. With --film selected
## sections run in real time at 60 Hz.
var viewer
var drive
var event
var shots := {}
var film := "--film" in OS.get_cmdline_user_args()
var laps := 10 if "--ten" in OS.get_cmdline_user_args() else 3
var folder := OS.get_environment("F1_GP_CAPTURE")


func _initialize():
	run.call_deferred()


func mark(label: String, seconds := 0.):
	if shots.has(label):
		return
	shots[label] = Engine.get_process_frames()
	print("Chapter • ", shots[label], " • ", label)
	if film:
		for i in roundi(seconds * 60.):
			await process_frame
	elif folder:
		drive.panel.queue_redraw()
		await process_frame
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		check(image.save_png(folder.path_join(label + ".png")) == OK, label)


func choose(key: String):
	if folder and not film:
		drive.panel.queue_redraw()
		await RenderingServer.frame_post_draw
		var ui = drive.panel
		if not ui.buttons.has(key):
			check(false, "Missing " + key)
			return
		check(ui.hit_test(ui.buttons[key].get_center()) == key, "Hidden " + key)
		var click := InputEventMouseButton.new()
		click.position = ui.buttons[key].get_center()
		click.button_index = MOUSE_BUTTON_LEFT
		click.pressed = true
		viewer._unhandled_input(click)
		click.pressed = false
		viewer._unhandled_input(click)
	else:
		drive.action(key)


func setup(number: int):
	await mark("start", 2.)
	await choose("start/single")
	await choose("start/driver")
	await mark("drivers", 2.)
	await choose("start/pick/%d" % number)
	if laps == 3:
		await choose("start/dec/distance")
	await mark("selection", 2.8)
	await choose("start/grid")
	event = drive.interactive
	sim = event.sim
	check(sim.board.distance == laps and sim.player.number == number, "Selected grid")
	await choose("next_set/HARD")
	var stop := 1 if laps == 3 else 4
	await choose("plan/%d" % stop)
	check(sim.pit.requested == stop, "Pre-race plan")
	await mark("grid", 2.4)
	await choose("pause")
	check(drive.started and not drive.paused, "Start")
	await mark("countdown")


func after_classification():
	pass


func race_to_flag(expect_stop := true):
	var command := Vector3.UP
	var window := ""
	var box_time := -1.
	var last_lap := 1
	var survey := folder and "--corners" in OS.get_cmdline_user_args()
	var turn := 0
	for frame in 55000:
		if drive.paused or event.finished:
			break
		if sim.pit.visit and sim.pit.visit.work_time > 0.:
			box_time = sim.time - sim.pit.visit.work_time
		if car.lap.number != last_lap:
			last_lap = car.lap.number
		# Capture the second flying lap from the driver's seat. The pit
		# route can bypass the first corner on the service lap.
		if survey and last_lap == 3 and turn < track.turns.size():
			if car.station >= track.turns[turn][0] - 50. and not car.lap.opening:
				viewer.scenery.present(sim.time)
				await mark("turn-%02d" % (turn + 1))
				turn += 1
		var shot := ""
		if event.waiting():
			shot = "lights"
		elif sim.player.row.queued:
			shot = "hold"
		elif sim.pit.launching:
			shot = "release"
		elif sim.time <= sim.player.launch + 6.:
			shot = "start-line"
		elif sim.time >= sim.player.launch + 8. and sim.time <= sim.player.launch + 13.:
			shot = "cockpit"
		elif event.crew.closeup or (box_time > 0. and box_time < 4.):
			shot = "service"
		elif sim.pit.in_lane and box_time < 0.:
			if sim.pit.driver.box - sim.pit.index < 72.:
				shot = "approach"
		elif sim.pit.in_lane and sim.pit.index > track.pit_path.last - 75.:
			shot = "pit-exit"
		elif (
			(last_lap == sim.board.distance or sim.board.chequered_ms)
			and car.station > track.length - 330.
		):
			shot = "flag"
		if shot != window:
			if shot == "cockpit" or window == "cockpit":
				drive.action("toggle_pod")
			window = shot
		var live := film and not shot.is_empty()
		command.z = brake_for_traffic()
		if event.waiting():
			command.y = 0.
		else:
			command.y = 1.
		drive.controls.value = command
		drive.controls.lever_demand = command.y
		drive.advance(1. / 60. if live else .1, command, false)
		if live or (folder and shot and not shots.has(shot)):
			viewer.scenery.present(sim.time)
			drive.panel.queue_redraw()
		if shot and not shots.has(shot):
			if shot == "service" and box_time < 1. and not film:
				continue
			if shot == "lights" and event.countdown > 1. and not film:
				continue
			await mark(shot)
		if live:
			await process_frame
	if survey:
		check(turn == track.turns.size(), "Missed corner inspection")
	check(event.finished and drive.paused and not car.stopped, "Crossed the line")
	if expect_stop:
		check(
			shots.has("service") and sim.player.visits == 1 and sim.player.compound == "HARD",
			"Stop"
		)
	else:
		check(not sim.player.visits and not sim.player.row.ruling.disqualified, "Optional service")
	var elapsed := car.running_time
	for i in 350:
		if sim.finished:
			break
		drive.update(1. / 60.)
	check(
		(
			sim.finished
			and elapsed == car.running_time
			and sim.board.classified == track.roster.grid.size()
		),
		"Classify"
	)
	check(sim.board.fastest() != null and sim.board.player.road_place > 0, "Result details")
	await after_classification()
	await mark("classification", 3.8)
	await choose("best_laps")
	check(event.report == event.Report.BEST_LAPS, "Personal bests")
	await mark("best-laps", 2.4)
	await choose("results")
	check(event.decisions, "Decisions")
	await mark("stewards", 1.8)
	await choose("results")
	check(event.report == event.Report.ORDER, "Return to classification")


func run():
	var args := OS.get_cmdline_user_args()
	var i := args.find("--driver")
	var number := int(args[i + 1]) if i >= 0 and i + 1 < args.size() else 4
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	drive = viewer.drive
	if not drive or not drive.track.roster.drivers.has(number):
		push_error("Use -- --drive Miami --driver 4 or another valid combination")
		quit(1)
		return
	drive._notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
	drive.controls.select(-1)
	drive.sound.muted = not film
	track = drive.track
	car = drive.car
	await process_frame
	await setup(number)
	await race_to_flag()
	await choose("start")
	await choose("start/settings")
	check(
		drive.menu.page == "settings" and "controls" not in drive.menu.actions, "Finished settings"
	)
	await choose("start/back")
	drive.action("start/back")
	check(event.finished and drive.paused, "Lost results in settings")
	await choose("single_race")
	check(drive.menu.draft.number == number and drive.menu.draft.laps == laps, "New race defaults")
	drive.action("start/back")
	drive.action("start/back")
	check(event.finished and not drive.menu.opened, "Return to results")
	await choose("restart")
	check(drive.number == number and sim.player.number == number and not sim.tick, "Rematch grid")
	check(not sim.board.fastest() and not event.decisions and not sim.player.visits, "Stale result")
	await choose("single_race")
	await choose("start/driver")
	# Melbourne has only one Williams. Choose a different team in that case.
	var other: Dictionary = track.roster.teammate(number)
	var mate := int(other.number) if other else 16
	await choose("start/pick/%d" % mate)
	await choose("start/grid")
	check(drive.number == mate and drive.interactive.models.has(number), "Former seat missing")
	check(not drive.interactive.models.has(mate) and not viewer.race.api.active, "Invalid field")
	viewer.queue_free()
	await process_frame
	await process_frame
	print("Single Race finish • %d checks • %d failures" % [checks, failures])
	quit(int(failures != 0))
