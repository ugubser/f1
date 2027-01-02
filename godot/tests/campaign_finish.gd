extends "single_race_finish.gd"
## --drive Miami [--driver 16] [--three | --ten] [--mixed]. Enter through
## Start, run every tick, reload the entire game, check both tables and
## revisit every result. The sandbox is separate from normal player saves.
const Saves = preload("res://drive/campaign/saves.gd")
const Calendar = Saves.Calendar
# One turn marker per round, in calendar order. The optional movie runs
# these corners in real time. The rest of the lap uses the usual test clock.
const TURN := [1, 13, 9, 8, 2, 14, 2, 6, 14, 3, 3, 11, 5, 3, 3, 8, 8, 11, 1, 13, 1, 8, 13, 13]
var root_dir := "user://campaign-play-%d" % OS.get_process_id()
var preferences := root_dir.path_join("viewer.cfg")
var number := 16
var weather := 0
var tally := 0
var retry := "--retry" in OS.get_cmdline_user_args()
var settled := 0


func boot():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = preferences
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	drive = viewer.drive
	drive._notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
	drive.controls.select(-1)
	drive.sound.muted = not film
	await process_frame
	check(drive.menu.page == "home", "Start screen missing")


func stop():
	check(not viewer.race.api.active and not viewer.race.api.generation, "Campaign opened replay")
	viewer.queue_free()
	await process_frame
	await process_frame


func run():
	var args := OS.get_cmdline_user_args()
	var i := args.find("--driver")
	if i >= 0:
		number = int(args[i + 1])
	if "--mixed" in args:
		weather = Saves.Championship.MIXED
	if "--ten" not in args and "--three" not in args:
		laps = 1
	if DirAccess.make_dir_absolute(root_dir) != OK:
		push_error("Choose a clean test directory")
		quit(1)
		return
	await boot()
	await mark("01-start", 1.6)
	await choose("start/campaign")
	await choose("start/driver")
	await mark("02-driver", 1.6)
	await choose("start/pick/%d" % number)
	for j in 2 - [1, 3, 10].find(laps):
		await choose("start/dec/distance")
	if weather:
		await choose("start/dec/weather")
	await mark("03-car", 2.)
	await choose("start/create")
	await mark("04-season", 2.6)
	for index in Calendar.SESSIONS.size():
		await race_week(index)
		if failures:
			break
		if index in [0, 3]:
			await reopen(index + 1)
	if not failures:
		await reopen(Calendar.SESSIONS.size())
		var season = drive.campaigns.slots[0]
		check(
			(
				season.finished
				and "grid" not in drive.menu.actions
				and "warmup" not in drive.menu.actions
			),
			"Last race repeatable"
		)
		check(season.table.drivers[number].points == tally, "Incorrect return total")
		await choose("start/later")
		await choose("start/race/0")
		for index in Calendar.SESSIONS.size():
			check(drive.menu.campaign.round_index == index, "History navigation")
			await choose("start/race/%d" % posmod(index + 1, Calendar.SESSIONS.size()))
		await choose("start/back")
		await choose("start/back")
		await choose("start/back")
		await choose("start/single")
		await choose("start/grid")
		check(not drive.championship and drive.number == 16, "Season leaked to Single Race")
		check(
			drive.campaigns.slots[0] == season and season.finished, "Single Race replaced campaign"
		)
	await close_sandbox()
	print(
		(
			"Campaign playthrough #%d • %d rounds • %d points • %d checks • %d failures"
			% [number, settled, tally, checks, failures]
		)
	)
	quit(int(failures != 0))


func close_sandbox():
	var saves: Saves = drive.campaigns
	await stop()
	for side in 2:
		var file := saves.path(0, side)
		if FileAccess.file_exists(file):
			DirAccess.remove_absolute(file)
	DirAccess.remove_absolute(saves.directory)
	for name in DirAccess.get_files_at(root_dir):
		DirAccess.remove_absolute(root_dir.path_join(name))
	DirAccess.remove_absolute(root_dir)


func reopen(count: int):
	await stop()
	await boot()
	await choose("start/campaign")
	check(drive.menu.campaign.screen == "slots" and drive.menu.focus == "slot/0", "Save not found")
	await mark("resume-%d" % count, 1.5 if count == 1 else 0.)
	await choose("start/slot/0")
	check(drive.menu.campaign.season.next == count, "Round after reopening")
	check(drive.menu.campaign.season.table.drivers[number].points == tally, "Lost points on reload")


func race_week(index: int):
	var tag := "r%d-" % (index + 1)
	var s = drive.campaigns.slots[0]
	var controller = drive.controls
	var dash = drive.dashboard
	await choose("start/grid")
	drive = viewer.drive
	await process_frame
	check(drive.controls == controller and drive.dashboard == dash, "Controller or dashboard lost")
	check(
		drive.interactive and drive.championship == s and drive.round_index == index,
		"Selected round"
	)
	if failures:
		return
	drive._notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
	drive.sound.muted = not film
	event = drive.interactive
	sim = event.sim
	car = drive.car
	track = drive.track
	check(track.id == Calendar.SESSIONS[index] and drive.number == number, "Calendar or driver")
	check(sim.preset == s.sky(index) and sim.board.distance == laps, "Weather/distance")
	if laps > 1:
		var stop_lap: int = sim.pit.suggested_lap()
		await choose("plan/%d" % stop_lap)
		check(sim.pit.requested == stop_lap, "Strategy not set")
	if index == 0 or not film:
		await mark(tag + "grid", 1.7)
	await choose("pause")
	check(drive.started and not drive.paused, "Start failed")
	if failures:
		return
	var current := ""
	var marker: int = track.turns[TURN[index] - 1][0]
	var window := Vector2i(marker - 190, marker + 126)
	var view := "pod" if index % 2 else "chase"
	for step in (laps * 250 + 120) * 10:
		if drive.paused or event.finished:
			break
		var segment := ""
		if event.waiting():
			if not index and event.countdown < 2.:
				segment = "lights"
		elif not index and sim.time < 4.:
			segment = "start"
		elif (
			not car.lap.opening
			and car.lap.number == (2 if index == 2 and laps > 1 else 1)
			and car.station >= window.x
			and car.station < window.y
		):
			segment = view
		elif (
			index == Calendar.SESSIONS.size() - 1
			and not car.lap.opening
			and car.station > track.length - 220.
			and car.lap.number == laps
		):
			segment = "flag"
		elif event.crew.closeup and not index:
			segment = "pit"
		if current != segment:
			if film and current:
				print("End • ", Engine.get_process_frames(), " • ", tag, current)
			if segment == "pod" or current == "pod":
				drive.action("toggle_pod")
			current = segment
			if film and segment:
				await mark(tag + segment)
		var live := film and not segment.is_empty()
		var command := Vector3(0., 0. if event.waiting() else 1., brake_for_traffic())
		drive.controls.value = command
		drive.controls.lever_demand = command.y
		drive.advance(1. / 60. if live else .1, command, false)
		if not segment.is_empty() and (live or (folder and not shots.has(tag + segment))):
			viewer.scenery.present(sim.time)
			drive.panel.queue_redraw()
			if live:
				await process_frame
			elif (
				(segment != "lights" or event.countdown < 1.)
				and (segment != "start" or sim.time > 2.)
			):
				await mark(tag + segment)
	if film and current:
		print("End • ", Engine.get_process_frames(), " • ", tag, current)
	check(drive.paused and event.finished and not car.stopped, "Stopped on " + track.title)
	if not event.finished:
		return
	var time_ms := sim.board.player.end_ms
	var store: Saves = drive.campaigns
	var original := store.directory
	if drive.pending_result:
		for key in ["restart", "reset", "start", "tour", "confirm", "single_race"]:
			drive.action(key)
		check(
			not drive.menu.opened and drive.interactive == event and drive.championship == s,
			"Escaped classification"
		)
		if retry and index == 0:
			# A different directory emulates a save that suddenly disappeared.
			store.directory += "-absent"
		if index == 2:
			check(drive.can_quit(), "Quit before the rest of the field crossed")
		else:
			for frame in 350:
				if sim.finished:
					break
				drive.update(1. / 60.)
	if retry and index == 0:
		check(
			drive.pending_result and drive.save_error and store.slots[0] == s,
			"Failed write credited"
		)
		await mark("save-failed")
		await choose("discard")
		check(drive.discard_prompt and drive.pending_result, "Unconfirmed discard")
		store.directory = original
		await choose("campaign")
	check(
		sim.finished and not drive.pending_result and sim.board.player.end_ms == time_ms,
		"Unsettled result " + drive.save_error
	)
	if failures:
		return
	var updated := store.slots[0]
	var earned: int = updated.results[index].player.points
	tally += earned
	settled += 1
	check(updated.next == index + 1 and updated == drive.championship, "Did not advance")
	check(updated.table.drivers[number].points == tally, "Incorrect driver score")
	check(Saves.new(preferences).slots[0].next == index + 1, "Not persisted at finish")
	print(
		(
			"%s • P%d • %d pts • total %d • %s"
			% [track.title, sim.board.position, earned, tally, updated.info.team]
		)
	)
	drive.action("restart")
	drive.update(0.)
	check(
		drive.interactive == event and event.finished and store.slots[0] == updated,
		"Result replayed"
	)
	await mark(tag + "result", 2.9 if index in [0, Calendar.SESSIONS.size() - 1] else 1.6)
	await choose("best_laps")
	check(event.report == event.Report.BEST_LAPS, "Best laps unavailable")
	await choose("results")
	check(event.decisions, "Stewards unavailable")
	await choose("results")
	if index % 2:
		drive.action("pause")
	else:
		await choose("campaign")
	check(drive.menu.campaign.screen == "hub" and drive.menu.opened, "Result to season")
	await mark(tag + "overview", 3.2 if index in [0, Calendar.SESSIONS.size() - 1] else 2.)
	await choose("start/drivers")
	await mark(tag + "drivers", 2.4 if updated.finished else 0.)
	if index == 0:
		await choose("start/scoring")
		await mark(tag + "points", 3.)
		await choose("start/back")
	await choose("start/teams")
	await mark(tag + "teams", 2.4 if updated.finished else 0.)
	await choose("start/back")
	if index < drive.menu.campaign.offset:
		await choose("start/earlier")
	await choose("start/race/%d" % index)
	await mark(tag + "history", 1.9 if index == 0 else 0.)
	await choose("start/back")
