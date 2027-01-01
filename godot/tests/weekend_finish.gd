extends "campaign_finish.gd"
## --drive Miami [--three | --ten] [--retry] [--film]. Open a saved
## weekend, drive both grids, restart the app between the two qualifying
## sessions and verify every visible action against the rendered screen.
const Run = preload("res://drive/weekend/run.gd")
var race_store: String


func page(label: String, seconds := 0.):
	await mark(label, seconds)
	if not folder or film:
		return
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
			check(panel.buttons.has("start/" + action), label + " hidden " + action)


func run():
	if DirAccess.make_dir_absolute(root_dir) != OK:
		quit(1)
		return
	await boot()
	if not drive or drive.track.id != V.MIAMI:
		push_error("Run with -- --drive Miami")
		quit(1)
		return
	if "--ten" not in OS.get_cmdline_user_args() and "--three" not in OS.get_cmdline_user_args():
		laps = 1
	await choose("start/campaign")
	await choose("start/weekends")
	await page("01-format", 1.5)
	await choose("start/pick/1")
	for j in 2 - [1, 3, 10].find(laps):
		await choose("start/dec/distance")
	await page("02-season", 1.7)
	await choose("start/create")
	await page("03-calendar", 1.7)
	await choose("start/grid")
	if drive.menu.page != "weekend":
		push_error("No race weekend")
		quit(1)
		return
	await page("04-weekend", 2.)
	await choose("start/skip")
	await page("05-practice-skip")
	await choose("start/back")
	await timed("FP1", "06", true)
	if not failures:
		await timed("FP1", "07")
		await page("07-session")
		await choose("start/stage/FP1")
		await page("08-practice")
		await choose("start/laps")
		await page("08-my-laps", 2.)
		await choose("start/back")
		check(drive.weekend.current.runs == 2, "Lost practice attempts")
		await choose("start/back")
		await choose("start/end")
		await choose("start/grid")
		await page("09-skip-grid")
		await choose("start/back")
		await knockout("SQ", "10")
	if not failures:
		await run_race("Sprint", "20")
	if not failures:
		check(drive.weekend.stage == "Q1", "Sunday order")
		await page("21-qualifying", 1.8)
		await choose("start/stage/Sprint")
		await page("22-sprint-points", 2.)
		await choose("start/order")
		await page("23-sprint-grid")
		await choose("start/result")
		await choose("start/back")
		await choose("start/back")
		await page("24-sprint-overview")
		await choose("start/drivers")
		await page("25-sprint-standings", 1.6)
		await choose("start/teams")
		await page("26-sprint-teams")
		await choose("start/scoring")
		await page("27-points")
		await reopen(0)
		await choose("start/grid")
		check(drive.menu.weekend.meeting.stage == "Q1", "Sprint replay after reload")
		await knockout("Q", "30")
	if not failures:
		await run_race("GP", "40")
	if not failures:
		await page("41-weekend-result", 2.3)
		check(not drive.weekend.stage and drive.championship.next == 1, "Round did not end")
		await choose("start/done")
		await page("42-overview", 2.)
		await reopen(1)
		await choose("start/race/0")
		check("launch" not in drive.menu.actions, "Completed round can be raced twice")
		await page("43-archive")
		await choose("start/stage/FP1")
		await choose("start/laps")
		check(drive.menu.weekend.meeting.reports.FP1.runs == 2, "Lost practice on disk")
		await page("43-my-laps")
		await choose("start/back")
		await choose("start/back")
		await choose("start/stage/GP")
		await page("44-race-history")
		await choose("start/order")
		await page("45-GP-grid")
		await choose("start/back")
		await choose("start/back")
		await choose("start/grid")
		await page("46-monaco", 1.8)
		check(drive.menu.weekend.meeting.stage == "FP1", "Monaco practice")
		await choose("start/skip")
		await choose("start/commit")
		await choose("start/grid")
		await choose("start/commit")
		await choose("start/stage/GP")
		await page("47-monaco-grid")
		await choose("start/back")
		await choose("start/launch")
		drive = viewer.drive
		await process_frame
		check(
			drive.track.id == V.MONACO and drive.interactive and drive.championship.next == 1,
			"Monaco grid"
		)
		await page("48-monaco-garage")
		await reopen(1)
		check(drive.menu.campaign.season.current.stage == "GP", "Skipped sessions lost")
	var saves: Saves = drive.campaigns
	await stop()
	for side in 2:
		if FileAccess.file_exists(saves.path(0, side)):
			DirAccess.remove_absolute(saves.path(0, side))
	DirAccess.remove_absolute(saves.directory)
	for name in DirAccess.get_files_at(root_dir):
		DirAccess.remove_absolute(root_dir.path_join(name))
	DirAccess.remove_absolute(root_dir)
	print(
		(
			"Weekend playthrough • %d races • %d pts • %d checks • %d failures"
			% [settled, tally, checks, failures]
		)
	)
	quit(int(failures > 0))


func timed(stage: String, tag: String, test_retry := false):
	var w: Run.Weekend = drive.menu.weekend.meeting
	check(w.stage == stage, "Incorrect stage " + stage)
	await choose("start/launch")
	drive = viewer.drive
	drive._notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
	drive.controls.poll(0.)
	var timing: Run = drive.timing
	check(
		timing and timing.stage == stage and not drive.interactive and not drive.gp,
		stage + " event"
	)
	if not timing:
		return
	car = drive.car
	track = drive.track
	var showcase := stage == "SQ1"
	var count: int = w.current.valid
	await page(tag + "-setup", 1.7 if showcase else 0.)
	await choose("pause")
	check(drive.started and not drive.paused, stage + " launch")
	if drive.paused:
		return
	var old_store: String = drive.campaigns.directory
	if retry and test_retry:
		drive.campaigns.directory += "-missing"
	for frame in 5000:
		if drive.paused or timing.finished:
			break
		var phase := ""
		if timing.countdown > 0. and timing.countdown < 1.:
			phase = "lights"
		elif car.lap.elapsed > 50. and car.lap.elapsed < 54.:
			phase = "sector"
		elif car.lap.elapsed > 110. and car.lap.elapsed < 116.:
			phase = "finish"
		var rolling := film and showcase and phase != ""
		var lift: bool = (
			stage == "FP1" and not count and car.lap.elapsed > 83. and car.lap.elapsed < 85.
		)
		var command := Vector3.ZERO if lift else Vector3.UP
		drive.controls.value = command
		drive.controls.lever_demand = command.y
		drive.advance(1. / 60. if rolling else .1, command, false)
		if (
			phase
			and not drive.paused
			and (rolling or (folder and not shots.has(tag + "-" + phase)))
		):
			viewer.scenery.present(car.running_time)
			drive.panel.queue_redraw()
			if rolling:
				await process_frame
			else:
				await mark(tag + "-" + phase)
	check(drive.paused and timing.finished and not car.stopped, stage + " finish")
	if retry and test_retry:
		check(
			drive.pending_result and drive.save_error and not drive.can_quit(), "Lost unposted lap"
		)
		await page(tag + "-save-failure")
		await choose("discard")
		check(drive.discard_prompt and drive.pending_result, "Discarded lap early")
		drive.campaigns.directory = old_store
		await choose("weekend")
	check(
		timing.report and timing.report.valid == count + 1 and not drive.pending_result,
		stage + " lap saved " + drive.save_error
	)
	if failures:
		return
	check(
		timing.report.attempts.back().splits[2] == car.lap.last_splits[2],
		stage + " lost sector time"
	)
	await page(tag + "-result", 1.9 if showcase else 0.)
	await choose("weekend")
	check(drive.menu.weekend.meeting == drive.championship.current, stage + " stale session")


func knockout(prefix: String, tag: String):
	for i in 3:
		var stage := prefix + str(i + 1)
		if not drive.menu.weekend.meeting.timed:
			break
		var stamp := tag + "-" + stage
		await page(stamp + "-garage", 1.4 if i == 0 else 0.)
		await timed(stage, stamp)
		if failures:
			return
		await choose("start/stage/" + stage)
		await page(stamp + "-times", 1.8 if i == 0 else 0.)
		await choose("start/back")
		await choose("start/end")
	check(not drive.menu.weekend.meeting.timed, "Did not reach the grid")


func run_race(stage: String, tag: String):
	var w: Run.Weekend = drive.menu.weekend.meeting
	check(w.stage == stage, "Incorrect race mode")
	await page(tag + "-garage", 1.5)
	await choose("start/stage/" + stage)
	await page(tag + "-order", 2.)
	await choose("start/back")
	await choose("start/launch")
	drive = viewer.drive
	await process_frame
	drive.controls.poll(0.)
	event = drive.interactive
	sim = event.sim
	car = drive.car
	track = drive.track
	check(w.matches(sim) and sim.sprint == (stage == "Sprint"), stage + " bad grid")
	if not sim.sprint and laps > 1:
		await choose("plan/%d" % sim.pit.suggested_lap())
	await page(tag + "-grid", 1.4)
	await choose("pause")
	check(drive.started and not drive.paused, stage + " lights")
	if failures:
		return
	shots.erase("lights")
	shots.erase("start-line")
	shots.erase("cockpit")
	race_store = drive.campaigns.directory
	if retry:
		drive.campaigns.directory += "-missing"
	await race_to_flag(not sim.sprint and laps > 1)
	for frame in 400:
		if not drive.pending_result:
			break
		drive.update(1. / 60.)
	check(
		sim.finished and drive.posted and not drive.pending_result,
		stage + " classification " + drive.save_error
	)
	if failures:
		return
	var result: Dictionary = drive.weekend.sprint if sim.sprint else drive.weekend.race
	tally += result.player.points
	settled += 1
	check(tally == drive.championship.table.drivers[number].points, stage + " scoring")
	var revision: int = drive.championship.revision
	drive.reset(true)
	check(drive.finished and drive.championship.revision == revision, stage + " replayed")
	await page(tag + "-finish", 2.)
	await choose("weekend")


func after_classification():
	if not retry:
		return
	var rev: int = drive.championship.revision
	check(drive.pending_result and drive.save_error and not drive.can_quit(), "Unposted finish")
	await page("20-save-error" if sim.sprint else "40-save-error")
	await choose("discard")
	check(drive.discard_prompt and drive.pending_result, "Accidental discard")
	drive.campaigns.directory = race_store
	await choose("weekend")
	check(drive.championship.revision == rev + 1 and not drive.pending_result, "Retry failed")
