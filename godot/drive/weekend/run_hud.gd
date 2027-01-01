extends RefCounted
## The rolling start, split comparison and lap receipt all use the
## same reference that was visible in the garage before the run.
const Run = preload("res://drive/weekend/run.gd")
const TrialHUD = preload("res://drive/trial_hud.gd")
const Start = preload("res://drive/start_hud.gd")
const Course = preload("res://drive/racing/course.gd")
const Strategy = preload("res://drive/racing/strategy_hud.gd")


static func remaining(ms: int) -> String:
	var secs := ceili(ms * .001)
	return "%02d:%02d" % [secs / 60, secs % 60]


static func aim(stage: String) -> String:
	var cut := Run.Timing.cutoff(stage)
	return ("Pole target" if cut else "Fastest rival") if cut < 2 else "P%d cut" % cut


static func runs(board: Dictionary) -> String:
	if board.runs == 1:
		return "1 valid lap" if board.valid else "1 run"
	if not board.valid:
		return "%d runs" % board.runs
	return "%d valid of %d runs" % [board.valid, board.runs]


static func objective(stage: String) -> String:
	var cut := Run.Timing.cutoff(stage)
	if not cut:
		return "Set a practice time. It won’t decide a qualifying position."
	if cut == 1:
		return "Fastest lap takes pole before grid penalties."
	return "The fastest %d advance. Only this session’s best lap counts." % cut


static func time(ui, ms: int) -> String:
	return ui.clock(.001 * ms) if ms else "—"


static func setup(ui, run: Run):
	var p := Vector2(ui.size.x - 700., ui.size.y - 254.)
	var w: Run.Weekend = ui.view.weekend
	ui.box(Rect2(p, Vector2(660, 220)), ui.PANEL, 16)
	ui.label(
		p + Vector2(22, 31),
		(
			"%s    /    RUN %02d    /    %s PACE"
			% [w.title(run.stage).to_upper(), w.current.runs + 1, Course.LEVELS[w.pace].to_upper()]
		),
		14,
		ui.GREEN,
		true
	)
	Strategy.ring(ui, p + Vector2(538, 26), run.compound)
	ui.label(p + Vector2(558, 31), run.compound.capitalize(), 15, ui.PAPER, true)
	for i in 3:
		var at := p + Vector2(22 + 206 * i, 51)
		var title: String = ["Time left", aim(run.stage), "Your best"][i]
		var value: String = [
			remaining(run.left(ui.view.car)),
			time(ui, run.target[2]),
			time(ui, run.personal[-1]) if run.personal else "—"
		][i]
		ui.box(Rect2(at, Vector2(201, 78)), ui.SURFACE, 8)
		ui.label(at + Vector2(14, 25), title, 15, ui.MUTED)
		ui.label(
			at + Vector2(14, 60), value, 24, ui.GREEN if i == 2 and run.personal else ui.PAPER, true
		)
	ui.label(p + Vector2(22, 161), objective(run.stage), 16, ui.PAPER, true)
	ui.label(
		p + Vector2(22, 191),
		"One flying lap. Cross the line before zero to finish your attempt.",
		15,
		ui.MUTED
	)


static func live(ui, run: Run):
	var car = ui.view.car
	var lap = car.lap
	var p := Vector2(26, 25)
	var left := run.left(car)
	var illegal: bool = lap.number and not lap.valid
	ui.box(Rect2(p, Vector2(303, 164)), ui.DARK, 13)
	var label := "FLYING LAP" if lap.number else "APPROACH"
	if illegal:
		label = "LAP DELETED"
	elif not left and lap.number:
		label = "FINAL LAP"
	ui.label(
		p + Vector2(16, 29),
		run.stage + "    /    " + label,
		14,
		ui.AMBER if illegal else ui.GREEN,
		true
	)
	Start.right(
		ui, p + Vector2(207, 29), remaining(left), 78, 16, ui.AMBER if left < 60000 else ui.PAPER
	)
	ui.label(
		p + Vector2(14, 70),
		ui.clock(lap.elapsed) if lap.number else "Cross the line",
		30 if lap.number else 23,
		ui.PAPER,
		true
	)
	ui.label(
		p + Vector2(16, 98), aim(run.stage) + "      " + time(ui, run.target[2]), 16, ui.MUTED, true
	)
	for i in 3:
		var at := p + Vector2(15 + 93 * i, 114)
		var label2 := "S%d" % (i + 1)
		var ink: Color = ui.MUTED
		if lap.splits.size() > i:
			var delta: int = lap.splits[i] - run.target[i]
			label2 = TrialHUD.delta(delta)
			ink = TrialHUD.tint(ui, delta)
		ui.box(Rect2(at, Vector2(87, 34)), ui.SURFACE, 6)
		ui.caption(Rect2(at, Vector2(87, 34)), label2, 14, ink)
	if illegal:
		ui.label(p + Vector2(1, 188), "Press R to end the run", 15, ui.AMBER, true)


static func results(ui, run: Run):
	var d = ui.view
	var p: Vector2 = (ui.size - Vector2(866, 454)) * .5
	var report := run.report
	var action := run.action
	var valid: bool = not action.cause
	var best: bool = valid and (not run.personal or action.splits[2] < run.personal[2])
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), Color(0, .02, .05, .45))
	ui.box(Rect2(p, Vector2(866, 454)), ui.PANEL, 18)
	var title := (
		"%s    /    %s    /    %s"
		% [
			d.track.title,
			d.track.roster.drivers[d.number].code,
			Run.Weekend.title(run.stage).to_upper()
		]
	)
	ui.label(p + Vector2(32, 44), title, 16, ui.GREEN, true)
	var status := "SAVED" if d.championship else "SINGLE RACE"
	if d.pending_result:
		status = "NOT SAVED"
	Start.right(
		ui, p + Vector2(580, 44), status, 254, 15, ui.AMBER if d.pending_result else ui.MUTED
	)
	var headline: String = time(ui, action.splits[2]) if valid else Run.Weekend.CAUSES[action.cause]
	ui.label(p + Vector2(29, 106), headline, 42, ui.PAPER if valid else ui.AMBER, true)
	if report:
		var position: String = (
			"P%d    /    %d" % [report.position, report.order.size()] if report.best else "No time"
		)
		Start.right(ui, p + Vector2(532, 104), position, 300, 31, ui.GREEN if valid else ui.PAPER)
	var comment := "New personal best" if best else "Time recorded"
	if not valid:
		comment = "No time recorded for this run"
	var reference := aim(run.stage) + "    " + time(ui, run.target[2])
	ui.label(p + Vector2(32, 142), comment + "    ·    " + reference, 17, ui.MUTED)
	var prev := 0
	var before := 0
	for i in 3:
		var at := p + Vector2(31 + 271 * i, 166)
		ui.box(Rect2(at, Vector2(260, 104)), ui.SURFACE, 10)
		ui.label(at + Vector2(17, 28), "SECTOR %d" % (i + 1), 14, ui.MUTED, true)
		var sector := "—"
		if valid:
			sector = time(ui, action.splits[i] - prev)
			var delta: int = action.splits[i] - prev - (run.target[i] - before)
			Start.right(
				ui, at + Vector2(115, 28), TrialHUD.delta(delta), 128, 15, TrialHUD.tint(ui, delta)
			)
			prev = action.splits[i]
			before = run.target[i]
		ui.label(at + Vector2(15, 76), sector, 29, ui.PAPER, true)
	var note := "Sector deltas use the estimated split of the target lap."
	if report:
		var personal := time(ui, report.best[2]) if report.best else "No time"
		note = (
			"Best    %s     /     %s left     /     %s"
			% [personal, remaining(run.left(d.car)), runs(report)]
		)
	ui.label(p + Vector2(33, 308), note, 17, ui.PAPER, true)
	if d.pending_result:
		ui.label(p + Vector2(33, 345), d.save_error, 16, ui.AMBER)
		ui.chip(
			"weekend", Rect2(p + Vector2(32, 372), Vector2(358, 53)), "Retry save    Enter", true
		)
		ui.chip(
			"discard",
			Rect2(p + Vector2(410, 372), Vector2(424, 53)),
			"Confirm discard    Esc" if d.discard_prompt else "Discard result…"
		)
	else:
		var next := "Try again or end the session in the weekend menu."
		if not run.left(d.car):
			next = "Time is up. Return to the weekend to confirm the result."
		elif report.cut > 1 and report.best:
			next = (
				"Inside the top %d. End the session to advance." % report.cut
				if report.position <= report.cut
				else "Outside the top %d. Try another run to advance." % report.cut
			)
		ui.label(p + Vector2(33, 342), next, 16, ui.MUTED)
		ui.chip(
			"weekend", Rect2(p + Vector2(32, 372), Vector2(520, 53)), "Race weekend    Enter", true
		)
		ui.chip("start", Rect2(p + Vector2(568, 372), Vector2(266, 53)), "Start menu    F3")
