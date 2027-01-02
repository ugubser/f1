extends "weekend_finish.gd"
## Exercise all 30 starts from the actual Campaign menu. Use the event
## grids, then repeat with --qualify to set the grids in the car. Optional
## --driver 43 and --three or --ten. The default is a one-lap season.


func run():
	var args := OS.get_cmdline_user_args()
	var i := args.find("--driver")
	if i >= 0:
		number = int(args[i + 1])
	if "--ten" not in args and "--three" not in args:
		laps = 1
	if DirAccess.make_dir_absolute(root_dir) != OK:
		quit(1)
		return
	await boot()
	await choose("start/campaign")
	await choose("start/weekends")
	await choose("start/pick/1")
	await choose("start/driver")
	await choose("start/pick/%d" % number)
	for j in 2 - [1, 3, 10].find(laps):
		await choose("start/dec/distance")
	await choose("start/create")
	for index in Calendar.SESSIONS.size():
		await meeting(index, "--qualify" in args)
		if failures:
			break
	if not failures:
		await reopen(Calendar.SESSIONS.size())
		var s: Saves.Championship = drive.menu.campaign.season
		check(s.finished and not s.current and settled == 30, "Incomplete calendar")
		check(s.table.drivers[number].starts == 24, "Sprint counted as a Grand Prix")
		await page("final-standings")
		await choose("start/drivers")
		await page("final-drivers")
		await choose("start/teams")
		await page("final-teams")
		await choose("start/back")
		for j in range(Calendar.SESSIONS.size() - 1, -1, -1):
			if j < drive.menu.campaign.offset:
				await choose("start/earlier")
			await choose("start/race/%d" % j)
			var w: Run.Weekend = drive.menu.weekend.meeting
			check(w.field.id == Calendar.SESSIONS[j] and not w.stage, "Wrong archive")
			check("launch" not in drive.menu.actions, "Replayable result")
			check((not w.sprint.is_empty()) == s.calendar.has_sprint(j), "Lost Sprint")
			await choose("start/back")
			check(drive.menu.campaign.offset <= j and j < drive.menu.campaign.end, "Lost page")
	await close_sandbox()
	print(
		"Calendar weekends #",
		number,
		" • ",
		settled,
		" races • ",
		tally,
		" points • ",
		checks,
		" checks • ",
		failures,
		" failures"
	)
	quit(int(failures > 0))


func meeting(index: int, qualify: bool):
	var menu = drive.menu
	var s: Saves.Championship = menu.campaign.season
	var id: int = Calendar.SESSIONS[index]
	var tag := "round-%02d" % (index + 1)
	check(s.next == index and s.player == number, tag + " selection")
	check(menu.campaign.offset <= index and index < menu.campaign.end, tag + " calendar page")
	await page(tag + "-overview")
	await choose("start/grid")
	check(menu.weekend.meeting == s.current and s.current.field.id == id, tag + " weekend")
	if failures:
		return
	await page(tag + "-schedule")
	await choose("start/skip")
	await choose("start/commit")
	var races := ["Sprint", "GP"] if s.calendar.has_sprint(index) else ["GP"]
	for stage in races:
		var prefix := "SQ" if stage == "Sprint" else "Q"
		var label: String = tag + "-" + stage
		check(drive.menu.weekend.meeting.stage == prefix + "1", label + " qualifying")
		if qualify:
			await knockout(prefix, label)
		else:
			await choose("start/grid")
			await choose("start/commit")
		if failures:
			return
		await run_race(stage, label)
		if failures:
			return
		check(track.id == id and drive.number == number, label + " grid transfer")
		if stage == "Sprint":
			check(drive.championship.next == index, label + " advanced early")
			await choose("start/back")
			await page(label + "-results")
			await reopen(index)
			await choose("start/grid")
	check(drive.championship.next == index + 1, tag + " advancement")
	await choose("start/done")
