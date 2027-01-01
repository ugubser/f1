extends "res://drive/start_hud.gd"
## Only the player's own recorded sector times contribute to this view.
## The sum of best sectors is a comparison tool and never sets a grid.
const Desk = preload("res://drive/weekend/menu.gd")
const RunHUD = preload("res://drive/weekend/run_hud.gd")
const BEST := Color("d5afff")


static func draw_sheet(ui, p: Vector2, desk: Desk):
	var w := desk.meeting
	var stage := desk.selected
	var sheet: Dictionary = w.reports[stage]
	var keys: Array = ui.view.menu.actions
	var title := "%s    /    My laps" % w.title(stage)
	ui.label(p + Vector2(0, 30), title, 26, ui.PAPER, true)
	if desk.from_hub:
		button(ui, p + Vector2(785, 0), Vector2(190, 42), "times", "All drivers")
	button(
		ui,
		p + Vector2(990, 0),
		Vector2(186, 42),
		"back",
		"‹  Weekend" if desk.from_hub else "‹  All drivers"
	)
	var headings := [
		[17, "RUN"],
		[115, "SECTOR 1"],
		[260, "SECTOR 2"],
		[405, "SECTOR 3"],
		[565, "LAP TIME"],
		[742, "TO TARGET"],
		[917, "RESULT"]
	]
	for label in headings:
		ui.label(p + Vector2(label[0], 80), label[1], 14, ui.MUTED, true)
	var first: int = sheet.runs - desk.offset
	var count := mini(first, Desk.PER_PAGE)
	var height := minf(68., 250. / count)
	for i in count:
		row(ui, p + Vector2(0, 95 + i * height), sheet, first - i, height)
	var summary := p + Vector2(0, 348)
	ui.box(Rect2(summary, Vector2(WIDTH, 63)), PLATE, 9)
	ui.label(summary + Vector2(17, 38), "BEST", 15, BEST, true)
	if sheet.valid:
		for i in 3:
			ui.label(
				summary + Vector2(115 + 145 * i, 39),
				RunHUD.time(ui, sheet.sectors[i]),
				18,
				BEST,
				true
			)
		ui.label(summary + Vector2(565, 39), RunHUD.time(ui, sheet.best[2]), 18, ui.GREEN, true)
		var ideal: int = sheet.sectors[0] + sheet.sectors[1] + sheet.sectors[2]
		right(
			ui,
			summary + Vector2(731, 38),
			"Best sectors combined    /    " + RunHUD.time(ui, ideal),
			422,
			17,
			ui.MUTED
		)
	else:
		ui.label(summary + Vector2(115, 38), "No valid lap recorded", 17, ui.MUTED)
	var targets := Desk.Weekend.durations(w.clock.sectors(stage, sheet.target))
	var recorded := Desk.Weekend.durations(sheet.best) if sheet.valid else []
	for i in 3:
		var at := p + Vector2(397 * i, 422)
		ui.box(Rect2(at, Vector2(382, 82)), SURFACE, 9)
		ui.label(at + Vector2(16, 27), "S%d    /    Estimated target" % (i + 1), 14, ui.MUTED, true)
		ui.label(at + Vector2(15, 61), RunHUD.time(ui, targets[i]), 22, ui.PAPER, true)
		if recorded:
			var gap: int = recorded[i] - targets[i]
			right(ui, at + Vector2(211, 27), "Run %02d" % sheet.best_run, 152, 14, ui.MUTED)
			right(
				ui,
				at + Vector2(211, 61),
				RunHUD.TrialHUD.delta(gap),
				152,
				22,
				RunHUD.TrialHUD.tint(ui, gap)
			)
	var goal := RunHUD.aim(stage) + "    " + RunHUD.time(ui, sheet.target)
	ui.label(p + Vector2(1, 537), goal + "     /     " + RunHUD.runs(sheet), 17, BLUE, true)
	ui.label(
		p + Vector2(1, 566),
		"Your quickest complete lap counts. Purple marks your fastest sectors.",
		15,
		ui.MUTED
	)
	if sheet.runs > Desk.PER_PAGE:
		right(
			ui,
			p + Vector2(680, 548),
			"%d–%d of %d" % [first - count + 1, first, sheet.runs],
			160,
			16,
			ui.MUTED
		)
		if "newer" in keys:
			button(ui, p + Vector2(858, 519), Vector2(154, 44), "newer", "‹  Newer")
		if "older" in keys:
			button(ui, p + Vector2(1022, 519), Vector2(154, 44), "older", "Older  ›")


static func row(ui, pos: Vector2, sheet: Dictionary, number: int, height: float):
	var run: Dictionary = sheet.attempts[number - 1]
	var fastest: bool = sheet.best_run == number
	var ink: Color = ui.GREEN if fastest else ui.PAPER
	ui.box(
		Rect2(pos, Vector2(WIDTH, height - 5)),
		Color("19363e") if fastest else (SURFACE if number % 2 else PLATE),
		7
	)
	var p := pos + Vector2(0, height * .5 + 3)
	ui.label(p + Vector2(17, 0), "%02d" % number, 16, ink, true)
	if run.cause:
		ui.label(p + Vector2(115, 0), "No time", 16, ui.MUTED)
		ui.label(p + Vector2(917, 0), Desk.Weekend.CAUSES[run.cause], 16, ui.AMBER, true)
		return
	var times := Desk.Weekend.durations(run.splits)
	for i in 3:
		var tint: Color = BEST if times[i] == sheet.sectors[i] else ui.PAPER
		ui.label(p + Vector2(115 + i * 145, 0), RunHUD.time(ui, times[i]), 16, tint, true)
	ui.label(p + Vector2(565, 0), RunHUD.time(ui, run.splits[2]), 17, ink, true)
	var gap: int = run.splits[2] - sheet.target
	ui.label(
		p + Vector2(742, 0), RunHUD.TrialHUD.delta(gap), 16, RunHUD.TrialHUD.tint(ui, gap), true
	)
	ui.label(p + Vector2(917, 0), "Personal best" if fastest else "Valid", 16, ink, true)
