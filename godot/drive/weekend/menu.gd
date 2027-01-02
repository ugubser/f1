extends RefCounted
## The same schedule is available from Single Race and from each saved
## season. Browsing a different meeting never replaces the paused car.
const Saves = preload("res://drive/campaign/saves.gd")
const Championship = Saves.Championship
const SingleRace = Saves.SingleRace
const Weekend = Championship.Weekend
const PER_PAGE := 6
var meeting: Weekend
var preview: Weekend
var season: Championship
var index := -1
var screen := ""
var selected := ""
var previous := ""
var pending := ""
var message := ""
var displayed_grid: Weekend.Roster
var offset := 0
var from_hub := false


func single(menu, drive):
	var choice: SingleRace = menu.draft
	# A driver can inspect the grid before ever loading this circuit.
	# Keep those choices when backing up to Single Race within Start.
	for w in [drive.weekend if not drive.championship else null, preview]:
		if (
			w
			and w.stage
			and w.field.id == choice.roster.id
			and w.player == choice.number
			and w.distance == choice.distance
			and w.pace == choice.pace
			and w.performance == choice.performance
			and w.rules == choice.rules
			and w.weather == choice.weather
		):
			open(menu, drive, w)
			return
	open(
		menu,
		drive,
		Weekend.new(
			choice.roster,
			choice.number,
			choice.distance,
			choice.pace,
			choice.rules,
			choice.weather,
			choice.performance
		)
	)


func time_left(drive) -> int:
	if active(drive) and drive.timing:
		return drive.timing.left(drive.car)
	return meeting.remaining


func open(menu, drive, w: Weekend, owner: Championship = null, round_index := -1):
	season = owner
	index = round_index
	meeting = w
	menu.page = "weekend"
	message = ""
	hub(menu, drive)
	menu.redraw(drive)


func active(drive) -> bool:
	return drive.weekend == meeting and not drive.finished


func show(menu, what: String, keys: Array, focus := ""):
	screen = what
	menu.actions = keys
	menu.focus = focus if focus in keys else keys[0]


func hub(menu, drive, focus := ""):
	var w := meeting
	var live: bool = active(drive) and drive.started
	var keys: Array = []
	if not w.stage:
		keys.append_array(["done", "back"])
	elif not w.timed or w.can_run:
		keys.append("launch")
	if w.timed and not live:
		keys.append("end")
		# After a successful run, lead with the next stage. Leave another
		# attempt selected when the driver still needs to make the cut.
		if (
			not active(drive)
			and w.current.best
			and (w.current.cut <= 1 or w.current.position <= w.current.cut)
		):
			keys.erase("end")
			keys.push_front("end")
		if w.practice:
			keys.append("skip")
		elif w.stage.ends_with("1") and not w.current.runs:
			keys.append("grid")
	if live and drive.timing:
		keys.append("abandon")
	if w.timed and w.current.runs:
		keys.append("laps")
	elif w.stage and not w.timed:
		keys.append("view_grid")
	if w.stage:
		keys.append("back")
	for i in mini(w.step + 1, w.schedule.size()):
		keys.append("stage/" + w.schedule[i])
	if w.stage and not season and w.log and not live:
		keys.append("reset")
	show(menu, "hub", keys, focus)


func report(menu, stage: String):
	selected = stage
	var keys := ["back"]
	var finish := meeting.sprint if stage == "Sprint" else meeting.race
	if meeting.grids.has(stage):
		displayed_grid = Weekend.Grid.assemble(
			meeting.field,
			meeting.grids[stage].order,
			meeting.sprint_laps if stage == "Sprint" else 0
		)
		if finish:
			keys.append("order")
		show(menu, "result" if finish else "order", keys)
	else:
		if meeting.reports[stage].runs:
			keys.append("laps")
		show(menu, "times", keys)


func laps(menu, start: int, focus := ""):
	var count: int = meeting.reports[selected].runs
	offset = start
	var keys := ["back"]
	if from_hub:
		keys.append("times")
	if offset > 0:
		keys.append("newer")
	if offset + PER_PAGE < count:
		keys.append("older")
	show(menu, "laps", keys, focus)


func back(menu, drive, done := false):
	match screen:
		"confirm":
			hub(menu, drive, previous)
		"laps":
			if from_hub:
				hub(menu, drive, "laps")
			else:
				report(menu, selected)
				menu.focus = "laps"
		"times", "order", "result":
			hub(menu, drive, "stage/" + selected)
		"hub":
			if season:
				var key := "race/%d" % index if not done and index < season.next else ""
				menu.campaign.open(menu, drive, season.slot, key)
			else:
				preview = meeting
				menu.draft = SingleRace.new(meeting.field, meeting.player)
				menu.draft.distance = meeting.distance
				menu.draft.pace = meeting.pace
				menu.draft.performance = meeting.performance
				menu.draft.rules = meeting.rules as SingleRace.Ruling.Level
				menu.draft.weather = meeting.weather as SingleRace.Weather.Mode
				menu.configure("weekend")
				menu.preview()


func confirm(menu, key: String):
	previous = menu.focus
	pending = key
	show(menu, "confirm", ["back", "commit"])


func plan(drive) -> SingleRace:
	if season:
		return drive.campaigns.plan(season)
	var settings := SingleRace.new(meeting.field, meeting.player)
	settings.enter_weekend(meeting)
	return settings


func launch(menu, drive, confirmed := false):
	if active(drive):
		menu.close(drive)
		return
	if menu.editing and not confirmed:
		confirm(menu, "leave")
		return
	var settings := plan(drive)
	if not settings:
		message = "This season changed. Reopen the save."
		hub(menu, drive)
		return
	menu.close(drive)
	drive.prepare_race(settings)


func progress(menu, drive, kind: String):
	var w := meeting
	var attached: bool = drive.weekend == w
	var ready: bool = active(drive) and not drive.started
	var change := {"stage": w.stage, "kind": kind}
	if kind == "reset":
		meeting = Weekend.new(
			w.field, w.player, w.distance, w.pace, w.rules, w.weather, w.performance
		)
	elif season:
		var store: Saves = drive.campaigns
		if not store.progress(season, index, change):
			message = store.message
			hub(menu, drive)
			return
		season = store.slots[season.slot]
		meeting = season.current
	elif not w.accept(change):
		message = "The session has already changed."
		hub(menu, drive)
		return
	if ready or (kind == "reset" and attached):
		# The user backed out before leaving the garage. Refresh the
		# underlying setup as well, so closing Start cannot launch an old lap.
		var next := plan(drive)
		menu.close(drive)
		drive.prepare_race(next)
		drive.show_weekend()
		return
	if attached:
		drive.championship = season
		drive.weekend = meeting
	hub(menu, drive)


func action(menu, drive, key: String):
	if key == "select":
		key = menu.focus
	if key in ["previous", "next", "left", "right"]:
		menu.move(1 if key in ["next", "right"] else -1)
		return
	if not key in menu.actions:
		return
	message = ""
	match key.get_slice("/", 0):
		"back", "done":
			back(menu, drive, key == "done")
		"launch":
			launch(menu, drive)
		"stage":
			report(menu, key.get_slice("/", 1))
		"view_grid":
			report(menu, meeting.stage)
		"laps":
			from_hub = screen == "hub"
			if from_hub:
				selected = meeting.stage
			laps(menu, 0)
		"times":
			report(menu, selected)
		"older", "newer":
			laps(menu, offset + (PER_PAGE if key == "older" else -PER_PAGE), key)
		"order":
			show(menu, "order", ["back", "result"], "result")
		"result":
			show(menu, "result", ["back", "order"], "order")
		"end":
			if meeting.practice or meeting.current.best:
				progress(menu, drive, key)
			else:
				confirm(menu, key)
		"skip", "grid", "abandon", "reset":
			confirm(menu, key)
		"commit":
			if pending == "leave":
				launch(menu, drive, true)
			elif pending == "abandon":
				menu.close(drive)
				drive.reset(false)
			else:
				progress(menu, drive, pending)
