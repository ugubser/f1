extends RefCounted
## Show the raw order until the last finisher takes the flag. A time penalty
## can move someone across the line in the results without moving their car.
const Event = preload("res://drive/racing/event.gd")
const Entry = preload("res://drive/racing/entry.gd")
const Roster = preload("res://drive/racing/roster.gd")
const Course = preload("res://drive/racing/course.gd")
const Ruling = preload("res://drive/racing/ruling.gd")
const PER_PAGE := 9


static func draw(ui, at: Vector2, event: Event):
	var b := event.board
	var player := b.player
	var rule := player.ruling
	var time := player.score_ms if event.sim.finished else player.end_ms
	var title: String = "P%d    ·    %s" % [b.position, ui.clock(time * .001)]
	if rule.disqualified:
		title = "DSQ    ·    Tyre rule"
	elif event.sim.finished and rule.outstanding:
		title += "    (+%d s)" % rule.outstanding
	ui.label(at + Vector2(30, 100), title, 30, ui.AMBER if rule.disqualified else ui.PAPER, true)
	var best_laps := event.report == Event.Report.BEST_LAPS
	ui.chip(
		"best_laps",
		Rect2(at + Vector2(627, 64), Vector2(149, 44)),
		"Order    L" if best_laps else "Best laps    L",
		best_laps
	)
	ui.chip(
		"results",
		Rect2(at + Vector2(786, 64), Vector2(155, 44)),
		"Order    Tab" if event.decisions else "Stewards    Tab",
		event.decisions
	)
	var roster := event.sim.course.track.roster
	var fastest := b.fastest()
	var caption := "FASTEST LAP"
	var time_text := "No valid lap"
	if fastest:
		caption += "    /    LAP %d" % fastest.best_lap
		var code: String = roster.drivers[fastest.number].code
		time_text = "%s    %s" % [code, ui.clock(fastest.best_ms * .001)]
	ui.label(at + Vector2(415, 77), caption, 13, ui.MUTED, true)
	ui.label(at + Vector2(415, 103), time_text, 19, Color("d5afff"), true)
	var detail := (
		"%s  #%d   ·   %s   ·   Start  %s"
		% [
			roster.driver_name(player.number),
			player.number,
			roster.team(player.number),
			Roster.start_label(event.sim.player.spec)
		]
	)
	if event.sim.finished:
		detail += "   ·   Crossed P%d in %s" % [player.road_place, ui.clock(player.end_ms * .001)]
	detail += (
		"   ·   %s pace   ·   %s rules"
		% [Course.LEVELS[event.sim.course.level], Ruling.LEVELS[event.sim.rules]]
	)
	ui.label(at + Vector2(32, 134), detail, 15, ui.MUTED)
	if event.decisions:
		logbook(ui, at, event)
		return
	var leader: Entry.Result = b.order[0]
	for i in b.order.size():
		var row: Entry.Result = b.order[i]
		var p := at + Vector2(32 + (i / 10) * 464, 159 + (i % 10) * 37)
		var highlight := row == player
		var tint: Color = (
			row.color.darkened(.47) if highlight else (ui.SURFACE if i % 2 == 0 else ui.INK)
		)
		var ink: Color = ui.PAPER if highlight else ui.MUTED
		var excluded := row.ruling.disqualified
		ui.box(Rect2(p, Vector2(445, 35)), tint, 5)
		ui.label(
			p + Vector2(10, 23),
			"DSQ" if excluded else "%02d" % (i + 1),
			14,
			ui.AMBER if excluded else ink,
			true
		)
		ui.draw_rect(
			Rect2(p + Vector2(56, 8), Vector2(4, 19)), ui.PAPER if highlight else row.color
		)
		ui.label(p + Vector2(76, 23), row.code, 16, ui.PAPER, true)
		ui.label(p + Vector2(143, 23), "#%d" % row.number, 14, ink)
		if best_laps:
			var time_ink: Color = Color("e1c2ff") if row == fastest else ui.PAPER
			var best := "No valid lap"
			if row.best_ms:
				ui.label(p + Vector2(200, 23), "Lap %d" % row.best_lap, 14, ink)
				best = ui.clock(row.best_ms * .001)
			ui.draw_string(
				ui.bold, p + Vector2(295, 23), best, HORIZONTAL_ALIGNMENT_RIGHT, 135, 15, time_ink
			)
			continue
		ui.label(p + Vector2(200, 23), "%d L" % row.laps, 14, ink)
		if row.ruling.outstanding and not excluded:
			ui.label(p + Vector2(250, 23), "+%d s" % row.ruling.outstanding, 14, ui.AMBER, true)
		var value: String = gap(ui, row, leader, event.sim.finished)
		ui.draw_string(
			ui.bold,
			p + Vector2(304, 23),
			value,
			HORIZONTAL_ALIGNMENT_RIGHT,
			126,
			15,
			ui.AMBER if excluded else ui.PAPER
		)


static func gap(ui, row: Entry.Result, first: Entry.Result, settled: bool) -> String:
	if not row.done:
		return "Running"
	if row.ruling.disqualified:
		return "Tyre rule"
	var ms := row.score_ms if settled else row.end_ms
	if row == first or first.ruling.disqualified or not first.done:
		return ui.clock(ms * .001)
	if row.laps < first.laps:
		var lost := first.laps - row.laps
		return "+%d LAP%s" % [lost, "S" if lost > 1 else ""]
	return "+%.3f" % ((ms - (first.score_ms if settled else first.end_ms)) * .001)


static func logbook(ui, at: Vector2, event: Event):
	var b := event.board
	var entries := []
	for s in b.player.ruling.log:
		entries.append(["YOU", s])
	for s in event.sim.control.history:
		entries.append(["FLAG", s])
	for car in event.sim.rivals:
		for s in car.row.ruling.log:
			entries.append([car.row.code, s])
	var pages := maxi(1, ceili(float(entries.size()) / PER_PAGE))
	event.page = mini(event.page, pages - 1)
	var origin := at + Vector2(32, 153)
	ui.label(
		origin + Vector2(0, 26),
		"YOUR RECORD    /    " + b.player.ruling.summary(),
		15,
		ui.GREEN,
		true
	)
	if pages > 1:
		ui.caption(
			Rect2(origin + Vector2(698, 0), Vector2(96, 38)), "%d / %d" % [event.page + 1, pages]
		)
		if event.page:
			ui.chip("earlier", Rect2(origin + Vector2(586, 0), Vector2(110, 38)), "Previous")
		if event.page + 1 < pages:
			ui.chip("later", Rect2(origin + Vector2(795, 0), Vector2(111, 38)), "Next")
	if entries.is_empty():
		ui.label(
			origin + Vector2(0, 79), "Clean race. No flags, warnings or penalties.", 17, ui.PAPER
		)
	var start := event.page * PER_PAGE
	for i in mini(PER_PAGE, entries.size() - start):
		var p := origin + Vector2(0, 44 + i * 37)
		var item: Array = entries[start + i]
		var color: Color = (
			ui.GREEN if item[0] == "YOU" else (ui.AMBER if item[0] == "FLAG" else ui.MUTED)
		)
		ui.box(Rect2(p, Vector2(909, 35)), ui.SURFACE if i % 2 == 0 else ui.INK, 5)
		ui.label(p + Vector2(15, 23), item[0], 14, color, true)
		ui.label(p + Vector2(98, 23), item[1], 15, ui.PAPER, true)
