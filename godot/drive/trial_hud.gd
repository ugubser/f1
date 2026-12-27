extends RefCounted
## A reference is optional. Reveal recorded sector times only at each gate.
const Trial = preload("res://drive/trial.gd")
const BLUE := Color("8edfff")


static func split(splits: PackedInt32Array, i: int) -> int:
	if i >= splits.size():
		return 0
	return splits[i] - (splits[i - 1] if i else 0)


static func delta(ms: float) -> String:
	return "%+.3f" % (ms * .001)


static func tint(ui, ms: float) -> Color:
	return ui.GREEN if ms < 0. else (ui.RED if ms > 0. else ui.PAPER)


static func ghost_switch(ui, trial: Trial, rect: Rect2):
	ui.box(rect, ui.SURFACE, 7)
	ui.caption(
		rect,
		"Ghost   %s     L" % ("on" if trial.ghost_enabled else "off"),
		14,
		BLUE if trial.ghost_enabled else ui.MUTED
	)
	ui.button("reference", rect)


static func setup(ui, trial: Trial):
	var at := Vector2(ui.size.x - 480., ui.size.y - 254.)
	ui.box(Rect2(at, Vector2(440, 220)), ui.PANEL, 17)
	ui.label(at + Vector2(22, 31), "TIME TRIAL     /     FLYING START", 13, ui.MUTED, true)
	var best: String = ui.clock(trial.best.duration * .001) if trial.best.duration else "No lap yet"
	ui.label(at + Vector2(21, 67), "Personal best", 23, ui.PAPER, true)
	ui.draw_string(
		ui.bold, at + Vector2(218, 67), best, HORIZONTAL_ALIGNMENT_RIGHT, 198, 23, ui.GREEN
	)
	var hint := "One flying lap. Set a best to unlock your ghost."
	if trial.online:
		hint = (
			"Leclerc   ·   Lap %d   ·   " % trial.feed.reference.lap
			+ ui.clock(trial.reference_ms * .001)
		)
	elif trial.best.duration:
		hint = "Beat your saved lap with these driving aids."
	ui.label(at + Vector2(22, 95), hint, 15, ui.MUTED)
	if trial.fault_section >= 0:
		ui.chip("restart", Rect2(at + Vector2(22, 110), Vector2(153, 39)), "Restart lap    R")
		ui.chip(
			"choose",
			Rect2(at + Vector2(185, 110), Vector2(233, 39)),
			"Practise %s    P" % trial.fault_name()
		)
	elif ui.view.started:
		ui.chip(
			"restart", Rect2(at + Vector2(22, 110), Vector2(396, 39)), "Restart flying lap    R"
		)
	else:
		ui.chip("best", Rect2(at + Vector2(22, 110), Vector2(193, 39)), "My best", not trial.online)
		ui.chip(
			"leclerc",
			Rect2(at + Vector2(225, 110), Vector2(193, 39)),
			"Leclerc   ·   Lap %d" % trial.feed.reference.lap,
			trial.online
		)
	ghost_switch(ui, trial, Rect2(at + Vector2(22, 163), Vector2(159, 35)))
	ui.label(
		at + Vector2(205, 186),
		"Recorded lap   ·   API" if trial.online else "Local lap   ·   Offline",
		14,
		ui.MUTED
	)


static func timing(ui, trial: Trial):
	var car = trial.car
	var lap = car.lap
	var at := Vector2(28, 26)
	ui.box(Rect2(at, Vector2(264, 269)), ui.DARK, 14)
	var target := (
		"LECLERC     /     LAP %d" % trial.feed.reference.lap
		if trial.online
		else "MY BEST     /     OFFLINE"
	)
	ui.label(at + Vector2(16, 26), target, 13, BLUE, true)
	ui.label(at + Vector2(15, 68), ui.clock(lap.elapsed), 32, ui.PAPER, true)
	ui.draw_rect(Rect2(at + Vector2(16, 82), Vector2(232, 1)), ui.RAIL)
	var live := "SET A TIME"
	var color: Color = ui.MUTED
	if not lap.number:
		live = "%d m to timing line" % ceili(car.track.length - car.station)
	elif not lap.valid:
		live = "Invalid    ·    R retry    P corners"
		color = ui.AMBER
	elif is_finite(trial.gap_ms):
		live = "Gap     " + delta(trial.gap_ms) + " s"
		color = tint(ui, trial.gap_ms)
	elif trial.reference_ms:
		live = "Gap     —"
	ui.label(at + Vector2(16, 113), live, 17, color, true)
	for i in 3:
		var y := 143 + i * 31
		var ms := split(lap.splits, i)
		var base := split(trial.target, i)
		var current: bool = lap.number and i + 1 == lap.sector
		ui.label(at + Vector2(16, y), "S%d" % [i + 1], 15, ui.PAPER if current else ui.MUTED, true)
		ui.label(at + Vector2(66, y), "%.3f" % (ms * .001) if ms else "—", 15, ui.PAPER)
		if ms and base:
			ui.draw_string(
				ui.bold,
				at + Vector2(137, y),
				delta(ms - base),
				HORIZONTAL_ALIGNMENT_RIGHT,
				110,
				15,
				tint(ui, ms - base)
			)
	var mark := "Best" if not trial.online else "LEC"
	var time: String = ui.clock(trial.reference_ms * .001) if trial.reference_ms else "—"
	ui.label(at + Vector2(16, 247), "%s     %s" % [mark, time], 16, ui.MUTED, true)
	ghost_switch(ui, trial, Rect2(ui.size.x - 195, 76, 167, 36))


static func countdown(ui, seconds: float, speed: int):
	var rect := Rect2(ui.size.x * .5 - 131., 128., 262., 119.)
	ui.box(rect, ui.PANEL, 18)
	ui.caption(Rect2(rect.position, Vector2(262., 78.)), str(ceili(seconds)), 51)
	ui.caption(
		Rect2(rect.position + Vector2(0, 75), Vector2(262., 31.)),
		"FLYING START    ·    %d KM/H" % speed,
		14,
		BLUE
	)


static func start(ui, trial: Trial):
	if trial.countdown > 0.:
		countdown(ui, trial.countdown, roundi(trial.car.track.rolling_kmh))
	elif trial.online and trial.feed.phase == trial.feed.Phase.STARTING:
		var rect := Rect2(ui.size.x * .5 - 112., 122., 224., 42.)
		ui.box(rect, ui.DARK)
		ui.caption(rect, "Synchronising lap…", 15)


static func results(ui, trial: Trial):
	var at: Vector2 = (ui.size - Vector2(734, 536)) * .5
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), Color("040b17a8"))
	ui.box(Rect2(at, Vector2(734, 536)), ui.PANEL, 19)
	ui.label(
		at + Vector2(34, 46),
		trial.car.track.title + "     /     TIME TRIAL     /     FERRARI  #16",
		14,
		ui.MUTED,
		true
	)
	var lap = trial.car.lap
	var time: int = roundi(lap.last_time * 1000.)
	var title := "Personal best" if trial.personal_best else "Lap complete"
	if not trial.valid:
		title = "Invalid lap"
	ui.label(at + Vector2(32, 104), title, 34, ui.PAPER, true)
	ui.draw_string(
		ui.bold,
		at + Vector2(356, 104),
		ui.clock(time * .001),
		HORIZONTAL_ALIGNMENT_RIGHT,
		342,
		34,
		ui.GREEN if trial.valid else ui.AMBER
	)
	var other := "LECLERC  /  %d" % trial.feed.reference.lap if trial.online else "PREVIOUS BEST"
	for i in 4:
		ui.label(
			at + Vector2([48, 196, 364, 572][i], 160),
			["SECTOR", "YOU", other, "DELTA"][i],
			13,
			ui.MUTED,
			true
		)
	for i in 4:
		var row := at + Vector2(32, 176 + 49 * i)
		ui.box(Rect2(row, Vector2(670, 45)), Color("1e3a47") if i == 3 else ui.SURFACE, 6)
		var score := time if i == 3 else split(lap.last_splits, i)
		var base := trial.reference_ms if i == 3 else split(trial.target, i)
		ui.label(row + Vector2(16, 29), "Lap" if i == 3 else "S%d" % [i + 1], 17, ui.PAPER, true)
		ui.label(
			row + Vector2(164, 29), ui.clock(score * .001) if score else "—", 17, ui.PAPER, true
		)
		ui.label(row + Vector2(332, 29), ui.clock(base * .001) if base else "—", 17, ui.MUTED)
		if score and base:
			ui.label(row + Vector2(540, 29), delta(score - base), 17, tint(ui, score - base), true)
	var note := "Records are local to this circuit, handling version and driving aids."
	if not trial.valid:
		note = "Lap excluded. Stay inside track limits and pass each gate in order."
		if trial.fault_section >= 0:
			note = "Lap excluded. Press P to practise the approach to %s." % trial.fault_name()
		if not trial.matching_settings:
			note = "Driving aids changed during this lap. Restart to set a best."
	elif trial.personal_best and not trial.saved:
		note = "Could not save this record to disk."
	ui.label(at + Vector2(34, 415), note, 15, ui.MUTED)
	var review := "Review corners   Tab" if trial.valid else "Practise a corner   Tab"
	ui.chip("restart", Rect2(at + Vector2(32, 450), Vector2(172, 53)), "Setup    Enter", true)
	ui.chip("choose", Rect2(at + Vector2(214, 450), Vector2(182, 53)), review)
	ui.chip("solo", Rect2(at + Vector2(406, 450), Vector2(122, 53)), "Solo practice")
	ui.chip("gp", Rect2(at + Vector2(538, 450), Vector2(164, 53)), trial.car.track.event)
