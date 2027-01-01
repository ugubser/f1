extends "res://drive/campaign/hud.gd"
## Weekend schedule and session sheets. The same rows double as a
## read-only archive when a completed round is opened from the calendar.
const Desk = preload("res://drive/weekend/menu.gd")
const Weekend = Desk.Weekend
const Grid = Weekend.Grid
const Timing = Weekend.Timing
const RunHUD = preload("res://drive/weekend/run_hud.gd")
const LapSheet = preload("res://drive/weekend/lap_sheet.gd")
const Strategy = preload("res://drive/racing/strategy_hud.gd")


static func draw_weekend(ui, menu: Menu):
	var at: Vector2 = (ui.size - Vector2(WIDTH, 720)) * .5
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), BACK)
	header(ui, at, menu)
	var desk := menu.weekend
	var p := at + Vector2(0, 83)
	match desk.screen:
		"hub":
			schedule(ui, p, desk)
			briefing(ui, p + Vector2(503, 0), desk)
		"laps":
			LapSheet.draw_sheet(ui, p, desk)
		"confirm":
			confirm_action(ui, p, desk)
		_:
			details(ui, p, desk)
	if desk.message:
		ui.box(Rect2(at + Vector2(489, 622), Vector2(687, 39)), PLATE, 8)
		ui.label(at + Vector2(503, 648), desk.message, 15, ui.AMBER, true)
	footer(ui, at)


static func distance(w: Weekend, key: String) -> String:
	if Timing.MINUTES.has(key):
		return "%d min" % Timing.MINUTES[key]
	var n := w.sprint_laps if key == "Sprint" else w.grand_laps
	return "1 lap" if n == 1 else "%d laps" % n


static func stage_status(ui, w: Weekend, stage: String) -> String:
	if stage == w.stage:
		if w.timed:
			return RunHUD.remaining(ui.view.menu.weekend.time_left(ui.view))
		return Roster.start_label(w.grid_for_race().drivers[w.player])
	if not w.reports.has(stage):
		var finish := w.sprint if stage == "Sprint" else w.race
		return (
			"%s    +%d pts" % [place_text(finish.player), finish.player.points]
			if finish
			else distance(w, stage)
		)
	var sheet: Dictionary = w.reports[stage]
	if sheet.event:
		return "2024 grid"
	if sheet.auto:
		return "Eliminated"
	if not sheet.best:
		return "Skipped" if stage.begins_with("FP") and not sheet.runs else "No time"
	return "P%d    %s" % [sheet.position, RunHUD.time(ui, sheet.best[2])]


static func schedule(ui, p: Vector2, desk: Desk):
	var w := desk.meeting
	var circuit: String = Catalog.entries[w.field.id].label
	var title := (
		"R%02d    /    %s" % [desk.index + 1, circuit] if desk.season else circuit + "    /    2024"
	)
	ui.label(p + Vector2(0, 32), title, 26, ui.PAPER, true)
	button(
		ui,
		p + Vector2(303, 0),
		Vector2(168, 43),
		"back",
		"‹  Season" if desk.season else "‹  Single Race"
	)
	var height := 54 if w.sprint_laps else 67
	for i in w.schedule.size():
		var stage: String = w.schedule[i]
		var pos := p + Vector2(0, 62 + i * height)
		var key := "stage/" + stage
		var current := w.stage == stage
		var past := i < w.step
		var rect := Rect2(pos, Vector2(471, height - 6))
		var ink: Color = ui.GREEN if current else (ui.PAPER if past else ui.MUTED)
		if past or current:
			item(ui, key, rect, ui.view.menu.focus == key)
		else:
			ui.box(rect, PLATE, 9)
		var y := (height - 6) * .5 + 6
		if current:
			ui.box(Rect2(pos + Vector2(17, y - 23), Vector2(65, 33)), HIGHLIGHT, 6)
		ui.caption(
			Rect2(pos + Vector2(8, 0), Vector2(83, height - 6)),
			"SPR" if stage == "Sprint" else stage,
			14,
			ink if current else (BLUE if past else ui.MUTED)
		)
		ui.label(pos + Vector2(96, y), w.title(stage), 16, ink, true)
		right(ui, pos + Vector2(282, y), stage_status(ui, w, stage), 148, 15, ink)
		if current or past:
			ui.label(pos + Vector2(445, y + 1), "›", 20, ui.MUTED, true)
	ui.label(
		p + Vector2(1, 571), "Select a session to check its times, grid or result.", 15, ui.MUTED
	)


static func briefing(ui, p: Vector2, desk: Desk):
	var w := desk.meeting
	var field := w.field
	var car: Dictionary = field.drivers[w.player]
	var accent := Color(car.color).lightened(.17)
	var menu: Menu = ui.view.menu
	ui.box(Rect2(p, Vector2(673, 425)), PLATE, 16)
	ui.draw_rect(Rect2(p + Vector2(27, 28), Vector2(5, 46)), accent)
	ui.label(p + Vector2(48, 44), field.driver_name(w.player), 22, ui.PAPER, true)
	ui.label(
		p + Vector2(48, 72),
		field.team(w.player) + "    /    " + CarSpec.NAMES[w.performance],
		16,
		accent,
		true
	)
	right(ui, p + Vector2(515, 68), str(w.player), 129, 47, accent)
	ui.draw_rect(Rect2(p + Vector2(28, 98), Vector2(615, 1)), BORDER)
	var label := "UP NEXT" if w.stage else "FINAL RESULT"
	if desk.active(ui.view):
		label = "PAUSED" if ui.view.started else "IN SETUP"
	ui.label(p + Vector2(28, 134), label, 14, BLUE, true)
	var title := w.title(w.stage)
	ui.label(p + Vector2(26, 179), title, 34, ui.PAPER, true)
	if w.timed:
		time_card(ui, p, w)
	elif w.stage:
		grid_card(ui, p, w)
	else:
		finish_card(ui, p, w)
	var primary: String = menu.actions[0]
	var text := "Go to grid    ›"
	var repeat := (
		"Start flying lap    ›" if not w.timed or not w.current.runs else "Another run    ›"
	)
	var end := "End session"
	if w.timed:
		text = repeat
		if w.current.best and w.current.cut > 1 and w.current.position <= w.current.cut:
			end = "Advance to " + w.schedule[w.step + 1] + "    ›"
	if desk.active(ui.view):
		text = "Return to session" if ui.view.started else "Return to setup"
	if primary == "end":
		text = end
	elif primary == "done":
		text = "Season overview" if desk.season else "Choose another race"
	var secondary := ""
	var label2 := ""
	if "abandon" in menu.actions:
		secondary = "abandon"
		label2 = "End run…"
	elif "end" in menu.actions and "launch" in menu.actions:
		secondary = "launch" if primary == "end" else "end"
		label2 = repeat if primary == "end" else end
	button(ui, p + Vector2(0, 439), Vector2(421 if secondary else 673, 59), primary, text, true)
	if secondary:
		button(ui, p + Vector2(435, 439), Vector2(238, 59), secondary, label2)
	var x := 0
	for key in ["skip", "grid", "laps", "view_grid"]:
		if key in menu.actions:
			var title2: String = {
				"skip": "Skip practice…",
				"grid": "Use 2024 grid…",
				"laps": "My laps",
				"view_grid": "Starting grid"
			}[key]
			button(ui, p + Vector2(x, 511), Vector2(197, 43), key, title2)
			x += 209
	if "reset" in menu.actions:
		button(ui, p + Vector2(480, 511), Vector2(193, 43), "reset", "New weekend…")
	elif desk.season:
		right(
			ui,
			p + Vector2(x, 541),
			"Slot %d    /    Autosave" % (desk.season.slot + 1),
			671 - x,
			14,
			ui.MUTED
		)
	else:
		right(ui, p + Vector2(x, 541), "Single weekend    /    No autosave", 671 - x, 14, ui.MUTED)


static func stats(ui, p: Vector2, titles: Array, values: Array):
	for i in 3:
		var at := p + Vector2(26 + 210 * i, 216)
		ui.box(Rect2(at, Vector2(199, 83)), SURFACE, 8)
		ui.label(at + Vector2(14, 26), titles[i], 14, ui.MUTED, true)
		ui.label(at + Vector2(14, 63), values[i], 23, ui.GREEN if i == 0 else ui.PAPER, true)


static func time_card(ui, p: Vector2, w: Weekend):
	var board := w.current
	var compound := Timing.compound(w.stage)
	Strategy.ring(ui, p + Vector2(515, 167), compound)
	right(ui, p + Vector2(529, 173), compound.capitalize(), 114, 17, ui.PAPER)
	var position := "Your best" if not board.best else "Your best    /    P%d" % board.position
	stats(
		ui,
		p,
		["Time left", RunHUD.aim(w.stage), position],
		[
			RunHUD.remaining(ui.view.menu.weekend.time_left(ui.view)),
			RunHUD.time(ui, board.target),
			RunHUD.time(ui, board.marks[w.player])
		]
	)
	var text := RunHUD.objective(w.stage)
	var note := (
		"Dry flying laps    ·    %s rivals    ·    %s"
		% [Menu.Course.LEVELS[w.pace], RunHUD.runs(board)]
	)
	var ink: Color = ui.MUTED
	if ui.view.menu.weekend.active(ui.view) and ui.view.started:
		note = "The clock is paused. Return to the car to finish this run."
	elif not w.can_run:
		note = "Session closed. Confirm the result to continue."
		ink = ui.AMBER
	elif board.best:
		var gap: int = board.best[2] - board.target
		note = ("%+.3f s to %s    ·    %s" % [gap * .001, RunHUD.aim(w.stage), RunHUD.runs(board)])
		ink = ui.GREEN if board.position <= maxi(board.cut, 1) else ui.MUTED
	var grid_note := (
		"You may skip the remaining practice sessions."
		if w.practice
		else "Review the times on the left before ending the session."
	)
	if w.practice and w.sprint_laps:
		grid_note = "Sprint Qualifying follows this single practice session."
	if not w.practice:
		var rules := Grid.decisions(int(w.clock.session(w.stage).session), w.clock.seats)
		if rules.has(w.player):
			var decision: Array = rules[w.player]
			grid_note = "Grid decision    /    " + Grid.note(decision) + "    ·    " + decision[1]
	ui.label(p + Vector2(28, 337), text, 17, ui.PAPER, true)
	ui.label(p + Vector2(28, 369), note, 16, ink)
	ui.label(p + Vector2(28, 398), grid_note, 15, ui.MUTED)


static func grid_card(ui, p: Vector2, w: Weekend):
	var grid: Dictionary = w.grids[w.stage]
	var field := w.grid_for_race()
	var seat: Dictionary = field.drivers[w.player]
	var q: int = grid.qualifying.find(w.player) + 1
	right(ui, p + Vector2(383, 173), "2024 grid" if grid.event else "Weekend grid", 258, 17, BLUE)
	stats(
		ui,
		p,
		["Start", "Qualifying", "Race distance"],
		[Roster.start_label(seat), "P%d" % q, distance(w, w.stage)]
	)
	var title := (
		"Sprint    ·    8 to 1 points    ·    No mandatory stop"
		if w.stage == "Sprint"
		else "Grand Prix    ·    Top ten score    ·    Fastest lap bonus"
	)
	var detail := (
		"Grid set by %s." % ("the 2024 starting order" if grid.event else "your qualifying session")
	)
	if grid.rules.has(w.player):
		var rule: Array = grid.rules[w.player]
		detail = "Your grid decision    /    %s    ·    %s" % [Grid.note(rule), rule[1]]
	elif w.player in grid.unclassified:
		detail = "Outside 107% or no time. Permission to start granted."
	var weather: String = Menu.Weather.NAMES[w.weather]
	ui.label(p + Vector2(28, 337), title, 17, ui.PAPER, true)
	ui.label(p + Vector2(28, 369), detail, 16, ui.AMBER if grid.rules.has(w.player) else ui.MUTED)
	ui.label(
		p + Vector2(28, 398),
		weather + "    ·    Open Starting grid for all grid decisions.",
		15,
		ui.MUTED
	)


static func finish_card(ui, p: Vector2, w: Weekend):
	var gp: Dictionary = w.race.player
	var sprint: int = w.sprint.player.points if w.sprint else 0
	var score: int = gp.points + sprint
	stats(
		ui,
		p,
		["Grand Prix", "GP points", "Weekend points"],
		[place_text(gp), str(gp.points), str(score)]
	)
	var winner := w.field.driver_name(w.race.winner.number) if w.race.winner else "No winner"
	ui.label(p + Vector2(27, 339), "Grand Prix winner    /    " + winner, 18, ui.PAPER, true)
	var text := "Open a session to review the results."
	if w.sprint:
		text = "Sprint    /    %s    ·    +%d points" % [place_text(w.sprint.player), sprint]
	ui.label(p + Vector2(28, 377), text, 17, ui.MUTED)


static func confirm_action(ui, p: Vector2, desk: Desk):
	var w := desk.meeting
	var title := "End %s without a time?" % w.stage
	var line1 := "You will start behind drivers who set a valid lap in this session."
	var line2 := "The remaining qualifying groups will run automatically."
	var apply := "End session"
	match desk.pending:
		"grid":
			title = "Use the 2024 starting grid?"
			line1 = "This skips all three qualifying stages for the next race."
			line2 = (
				"Grand Prix qualifying will still follow the Sprint."
				if w.stage == "SQ1"
				else "Your selected driver keeps the seat on the event grid."
			)
			apply = "Use 2024 grid"
		"skip":
			title = "Skip the rest of practice?"
			line1 = "Keep the laps you’ve already set and go straight to qualifying."
			line2 = "You can still drive every qualifying stage."
			apply = "Skip practice"
		"reset":
			title = "Start this weekend again?"
			line1 = "The timed laps, grids and results for this Single Race will be cleared."
			line2 = "Your driver and race settings will stay the same."
			apply = "New weekend"
		"leave":
			title = "Leave this session?"
			line1 = "The current run will end. Saved campaign results stay on disk."
			line2 = "You’ll go to the next session’s setup screen."
			apply = "Leave and continue"
		"abandon":
			title = "End this run?"
			line1 = "The run will use the time already spent on track."
			line2 = "Earlier valid laps stay on the timing sheet."
			apply = "End run"
	var at := p + Vector2(176, 106)
	ui.box(Rect2(at, Vector2(824, 326)), PLATE, 18)
	ui.label(at + Vector2(36, 62), title, 29, ui.PAPER, true)
	ui.label(at + Vector2(36, 117), line1, 18, ui.PAPER)
	ui.label(at + Vector2(36, 157), line2, 17, ui.MUTED)
	button(ui, at + Vector2(36, 223), Vector2(366, 62), "back", "Cancel")
	button(
		ui,
		at + Vector2(419, 223),
		Vector2(369, 62),
		"commit",
		apply,
		ui.view.menu.focus == "commit"
	)


static func details(ui, p: Vector2, desk: Desk):
	var w := desk.meeting
	var stage := desk.selected
	var name := w.title(stage)
	var result := desk.screen == "result"
	var order := desk.screen == "order"
	if result or order:
		name += "    /    " + ("Result" if result else "Starting grid")
	ui.label(p + Vector2(0, 30), name, 26, ui.PAPER, true)
	if "laps" in ui.view.menu.actions:
		button(ui, p + Vector2(785, 0), Vector2(190, 42), "laps", "My laps")
	elif result or "result" in ui.view.menu.actions:
		button(
			ui,
			p + Vector2(785, 0),
			Vector2(190, 42),
			"order" if result else "result",
			"Starting grid" if result else "Result"
		)
	button(ui, p + Vector2(990, 0), Vector2(186, 42), "back", "‹  Weekend")
	if result:
		var sprint := stage == "Sprint"
		classification(
			ui,
			p,
			w.sprint if sprint else w.race,
			desk.displayed_grid,
			Menu.Weather.NAMES[w.weather],
			sprint
		)
		return
	var sheet: Dictionary = w.grids[stage] if order else w.reports[stage]
	var n: int = sheet.order.size()
	var rows := ceili(n / 2.)
	var cols := [
		[13, "POS"],
		[80, "DRIVER"],
		[279, "GRID" if order else "TIME"],
		[402, "DECISION" if order else "TO BEST"]
	]
	if order:
		cols[1][0] = 82
		cols[0][1] = "GRID"
		cols[2] = [253, "QUAL"]
		cols[3] = [334, "DECISION"]
	for column in 2:
		var col := p + Vector2(column * 598, 0)
		for label in cols:
			ui.label(col + Vector2(label[0], 77), label[1], 13, ui.MUTED, true)
	var h := minf(69., 414. / rows)
	for i in n:
		var at := p + Vector2((i / rows) * 598, 92 + h * (i % rows))
		var number: int = sheet.order[i]
		var spec: Dictionary = w.field.drivers[number]
		var you: bool = number == w.player
		var ink: Color = ui.GREEN if you else ui.PAPER
		var height := h - 4
		ui.box(
			Rect2(at, Vector2(578, height)),
			HIGHLIGHT if you else (SURFACE if i % 2 == 0 else PLATE),
			6
		)
		ui.draw_rect(
			Rect2(at + Vector2(61, 7), Vector2(4, height - 14)), Color(spec.color).lightened(.15)
		)
		var line := at + Vector2(0, height * .5 + 5)
		var slot := "P%d" % (i + 1)
		if order:
			slot = Roster.start_label(desk.displayed_grid.drivers[number])
			if slot == "Pit lane":
				slot = "PIT"
		ui.label(line + Vector2(13, 0), slot, 15, ink, true)
		ui.label(line + Vector2(81, 0), w.field.driver_name(number), 15, ink, true)
		if order:
			var q: int = sheet.qualifying.find(number) + 1
			ui.label(line + Vector2(253, 0), "P%d" % q, 15, ui.MUTED)
			var text := "—"
			if sheet.rules.has(number):
				var decision: Array = sheet.rules[number]
				text = Grid.note(decision) + "  ·  " + decision[1]
			elif number in sheet.unclassified:
				text = "No time / 107% rule"
			ui.label(line + Vector2(334, 0), text, 14, ui.MUTED if text == "—" else ui.AMBER)
		else:
			var ms: int = sheet.marks[number]
			var top: int = sheet.marks[sheet.order[0]]
			ui.label(line + Vector2(279, 0), RunHUD.time(ui, ms), 15, ink, true)
			var gap := "—"
			if ms:
				gap = "+%.3f" % ((ms - top) * .001) if i else "Fastest"
			ui.label(line + Vector2(402, 0), gap, 14, ui.MUTED if i else PURPLE, true)
			if sheet.cut > 1 and i < sheet.cut:
				right(ui, line + Vector2(488, 0), "IN", 70, 14, ui.GREEN)
			if i + 1 == sheet.cut and sheet.cut > 1:
				ui.draw_rect(Rect2(at + Vector2(0, h - 3), Vector2(578, 2)), ui.AMBER)
	var caption := "2024 starting order" if sheet.event else "Grid after penalties"
	var note := "Qualifying positions are shown before penalties. PIT means a pit-lane start."
	if not order:
		caption = (
			"2024 qualifying times"
			if sheet.event
			else "Simulated targets    /    " + Menu.Course.LEVELS[w.pace] + " pace"
		)
		note = "A dash means no time. " + RunHUD.objective(stage)
		if sheet.event:
			note = "You chose the event grid. Advancement follows the 2024 classification."
		elif sheet.auto:
			note = "You were eliminated in an earlier session. The remaining cars set their times automatically."
		elif sheet.best:
			caption += ("    ·    P%d    ·    %s" % [sheet.position, RunHUD.runs(sheet)])
	if n <= 10:
		var y := 92 + h * rows + 16
		ui.box(Rect2(p + Vector2(0, y), Vector2(WIDTH, 54)), PLATE, 9)
		var info := "The top ten set their own times for the final grid."
		if not order and sheet.best:
			info = (
				"Your best lap    /    %s    ·    %+.3f s to pole"
				% [
					RunHUD.time(ui, sheet.best[2]),
					(int(sheet.best[2]) - int(sheet.marks[sheet.order[0]])) * .001
				]
			)
		ui.caption(Rect2(p + Vector2(0, y), Vector2(WIDTH, 54)), info, 17, ui.PAPER)
	ui.label(p + Vector2(1, 534), caption, 17, BLUE, true)
	ui.label(p + Vector2(1, 565), note, 15, ui.MUTED)
