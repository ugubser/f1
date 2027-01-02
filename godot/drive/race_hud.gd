extends RefCounted
## Draw the game standings only in Drive. The original result has its own
## tab, unlocked once the player has crossed the line.
const GrandPrix = preload("res://drive/grand_prix.gd")
const Standings = preload("res://drive/standings.gd")
const REF := Color("94dfff")
const BAND := Color("273346")


static func event_card(ui, gp: GrandPrix):
	var at := Vector2(ui.size.x - 480., ui.size.y - 250.)
	var b := gp.board
	ui.box(Rect2(at, Vector2(440, 216)), ui.PANEL, 17)
	ui.label(at + Vector2(23, 31), b.title + "   /   " + b.event.to_upper(), 13, ui.MUTED, true)
	ui.label(
		at + Vector2(22, 66),
		"%s P%d   ·   Ferrari  #16" % ["Restart" if b.skipped else "Grid", b.slot],
		25,
		ui.PAPER,
		true
	)
	var hint := "%d recorded rivals   ·   1× speed   ·   No contact" % (b.course.targets.size() - 1)
	if ui.view.started:
		hint = (
			"%s    ·    Lap %d / %d    ·    %s"
			% [
				place(b.position),
				ui.view.car.lap.number,
				b.distance,
				ui.clock(ui.view.car.running_time)
			]
		)
	ui.label(at + Vector2(23, 92), hint, 15, ui.MUTED)
	if ui.view.started:
		ui.chip("restart", Rect2(at + Vector2(22, 110), Vector2(396, 39)), "Back to starting grid")
	else:
		for i in 3:
			var laps: int = b.distances[i]
			var title: String = ["1 lap", "3 laps", "Full  ·  %d laps" % b.full][i]
			var rect := Rect2(at + Vector2(22 + 134 * i, 110), Vector2(126, 39))
			ui.chip("distance/%d" % laps, rect, title, laps == gp.distance)
	reference_chip(ui, gp, at + Vector2(22, 161))
	ui.label(
		at + Vector2(221, 184),
		"From lap 3   ·   No pits" if b.skipped else "Player pit lane closed",
		14,
		ui.MUTED
	)


static func reference_chip(ui, gp: GrandPrix, at: Vector2):
	var enabled := gp.opponents.reference
	var rect := Rect2(at, Vector2(180, 35))
	ui.box(rect, BAND if enabled else ui.SURFACE, 7)
	ui.button("reference", rect)
	ui.draw_circle(
		at + Vector2(17, 17.5),
		4.5,
		REF if enabled else ui.MUTED,
		enabled,
		-1. if enabled else 1.5,
		true
	)
	ui.label(
		at + Vector2(30, 23),
		"LEC ghost   %s    L" % ("on" if enabled else "off"),
		14,
		REF if enabled else ui.PAPER,
		true
	)


static func signal_lights(ui, gp):
	var mid: float = ui.size.x * .5
	var pit_start: bool = ui.view.interactive != null and ui.view.interactive.sim.pit.launching
	if gp.waiting() and ui.view.car.running_time > 0.:
		var badge := Rect2(mid - 114., 30., 228., 45.)
		ui.box(badge, ui.DARK, 9)
		ui.caption(badge, "Resuming the field…", 16)
		return
	if gp.waiting():
		var at := Vector2(mid - 165., 30.)
		ui.box(Rect2(at, Vector2(330, 99)), ui.PANEL, 19)
		for i in 5:
			var p := at + Vector2(53 + i * 56, 36)
			var lit: bool = i < gp.signals.lit
			ui.draw_circle(p, 22., Color("04060a"), true, -1., true)
			ui.draw_circle(p, 17., Color("ff243e") if lit else Color("421b2a"), true, -1., true)
			if lit:
				ui.draw_circle(p, 13., Color("ff4d54"), true, -1., true)
		ui.caption(
			Rect2(at + Vector2(0, 61), Vector2(330, 30)),
			"PIT START    ·    WAIT FOR RELEASE" if pit_start else "WAIT FOR LIGHTS OUT",
			14,
			ui.PAPER
		)
	elif ui.view.car.running_time < 1. and not pit_start:
		var rect := Rect2(mid - 85., 37., 170, 54)
		ui.box(rect, ui.GREEN)
		ui.caption(rect, "GO", 29, ui.INK)


static func place(position: int) -> String:
	return "P%02d" % position if position else "P —"


static func difference(row: Standings.Entry, player: Standings.Entry, length: int) -> String:
	if row.done:
		return "OUT" if row.retired else "FIN"
	if row.pit:
		return "PIT"
	# At pit release the car is physically beyond the starting stripe,
	# but still held behind the grid. Distances are meaningful once released.
	if player.queued or row.missing or not is_finite(row.progress):
		return "—"
	var gap := row.progress - player.progress
	var laps := int(gap / length)
	if laps:
		return "%+d LAP%s" % [laps, "" if absi(laps) == 1 else "S"]
	return "%+d m" % roundi(gap)


static func classification(ui, b):
	var at := Vector2(28, 26)
	var car = ui.view.car
	ui.box(Rect2(at, Vector2(244, 307)), ui.DARK, 14)
	ui.label(at + Vector2(15, 39), place(b.position), 29, ui.PAPER, true)
	ui.label(
		at + Vector2(98, 36),
		"LAP   %02d  /  %02d" % [car.lap.number, b.distance],
		17,
		ui.PAPER,
		true
	)
	ui.draw_rect(Rect2(at + Vector2(15, 54), Vector2(214, 1)), ui.RAIL)
	if not b.missing:
		var start := clampi(b.position - 3, 0, b.order.size() - 5)
		for i in 5:
			var row: Standings.Entry = b.order[start + i]
			var pos := at + Vector2(8, 63 + 30 * i)
			var yours: bool = row == b.player
			if yours:
				ui.box(Rect2(pos, Vector2(228, 29)), row.color.darkened(.43), 5)
			var ink: Color = ui.PAPER if yours else ui.MUTED
			ui.label(pos + Vector2(10, 20), "%02d" % [start + i + 1], 14, ink, true)
			ui.draw_rect(
				Rect2(pos + Vector2(42, 6), Vector2(4, 17)), Color.WHITE if yours else row.color
			)
			ui.label(pos + Vector2(58, 20), row.code, 15, ui.PAPER, true)
			var right := (
				"#%d" % row.number if yours else difference(row, b.player, car.track.length)
			)
			ui.draw_string(
				ui.bold, pos + Vector2(112, 20), right, HORIZONTAL_ALIGNMENT_RIGHT, 105, 14, ink
			)
	else:
		ui.label(at + Vector2(16, 106), "Field data incomplete", 15, ui.AMBER, true)
		ui.label(at + Vector2(16, 136), "Position unavailable", 14, ui.MUTED)
	ui.draw_rect(Rect2(at + Vector2(15, 222), Vector2(214, 1)), ui.RAIL)
	ui.label(at + Vector2(16, 251), ui.clock(car.lap.elapsed), 20, ui.PAPER, true)
	var flag := "S%d" % car.lap.sector if car.lap.valid else "INVALID"
	if (
		car.lap.valid
		and b.distance == b.full
		and (
			car.lap.number == b.full
			or (b.chequered_ms > 0 and car.running_time * 1000. >= b.chequered_ms)
		)
	):
		flag = "FINAL LAP"
	ui.draw_string(
		ui.bold,
		at + Vector2(131, 250),
		flag,
		HORIZONTAL_ALIGNMENT_RIGHT,
		95,
		14,
		ui.GREEN if car.lap.valid else ui.AMBER
	)
	if car.lap.last_time > 0. and car.lap.elapsed < 8.:
		var rect := Rect2(at + Vector2(0, 314), Vector2(244, 39))
		ui.box(rect, ui.DARK, 9)
		var previous: String = (
			"LAST   " + ui.clock(car.lap.last_time)
			if car.lap.last_valid
			else "PREVIOUS LAP INVALID"
		)
		ui.caption(rect, previous, 15, ui.GREEN if car.lap.last_valid else ui.AMBER)


static func tower(ui, gp: GrandPrix):
	classification(ui, gp.board)
	var at := Vector2(28, 26)
	var car = ui.view.car
	var b := gp.board
	ui.label(at + Vector2(16, 276), "Recorded field   ·   No contact", 13, ui.MUTED, true)
	var mode := "Estimated lines" if gp.opponents.hinted else "Recorded lines"
	ui.label(at + Vector2(16, 295), "Est. order   ·   " + mode, 12, ui.MUTED)
	var ghost := Vector2(ui.size.x - 208., 76.)
	reference_chip(ui, gp, ghost)
	if gp.opponents.reference:
		var row: Standings.Entry = b.field[Standings.SEAT]
		var rect := Rect2(ghost + Vector2(0, 39), Vector2(180, 31))
		ui.box(rect, ui.DARK, 7)
		ui.caption(rect, "LEC     " + difference(row, b.player, car.track.length), 14, REF)


static func results(ui, gp: GrandPrix):
	var at: Vector2 = (ui.size - Vector2(974, 684)) * .5
	var b := gp.board
	var field := b.recorded if gp.show_recorded else b.order
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), Color("030a1794"))
	ui.box(Rect2(at, Vector2(974, 684)), ui.PANEL, 22)
	for i in 21:
		if i % 2 == 0:
			ui.draw_rect(
				Rect2(at + Vector2(32 + 8 * (i % 7), 33 + 8 * (i / 7)), Vector2(8, 8)), ui.PAPER
			)
	var route := "%s  2024    /    %d LAP%s" % [b.title, b.distance, "" if b.distance == 1 else "S"]
	if b.skipped:
		route += " FROM RESTART"
		if gp.show_recorded and b.distance == b.full:
			route = "%s  2024    /    %d LAPS" % [b.title, b.full + b.skipped]
	ui.label(at + Vector2(104, 51), route, 16, ui.MUTED, true)
	var title := "P%d   ·   %s" % [b.position, ui.clock(b.player.score_ms * .001)]
	if gp.show_recorded:
		title = "Original classification" if b.distance == b.full else "Recorded crossings"
	ui.label(at + Vector2(30, 102), title, 34, ui.PAPER, true)
	var note := summary_text(b)
	if gp.show_recorded:
		note = (
			"Full field with Leclerc in car #16. "
			+ (
				"Classified results include time penalties."
				if b.distance == b.full
				else "Elapsed times at this distance in the Grand Prix."
			)
		)
	ui.label(at + Vector2(33, 135), note, 15, ui.MUTED)
	ui.chip(
		"personal",
		Rect2(at + Vector2(613, 34), Vector2(153, 42)),
		"Your result",
		not gp.show_recorded
	)
	ui.chip(
		"recorded",
		Rect2(at + Vector2(776, 34), Vector2(165, 42)),
		"Recorded  ·  Tab",
		gp.show_recorded
	)
	results_table(ui, at, field)
	var reason := "Local comparison   ·   No contact or player pit stops"
	if not gp.show_recorded:
		reason += "   ·   %d recoveries   ·   %d invalid laps" % [b.recoveries, b.invalid_laps]
		if b.interrupted:
			reason += "   ·   Interrupted recording"
	else:
		reason = "2024 %s   ·   OpenF1 race timing" % b.event
		if b.skipped:
			reason += (
				"   ·   Includes red flag" if b.distance == b.full else "   ·   Timed from restart"
			)
	ui.label(
		at + Vector2(33, 562),
		reason,
		14,
		ui.AMBER if b.interrupted and not gp.show_recorded else ui.MUTED
	)
	finish_buttons(ui, at)


static func results_table(ui, at: Vector2, field: Array[Standings.Entry], pending := false):
	for i in field.size():
		var p := at + Vector2(32 + (i / 10) * 464, 159 + (i % 10) * 37)
		var row := field[i]
		var highlight := row.number == Standings.SEAT
		var tint: Color = Color("a21f38") if highlight else (ui.SURFACE if i % 2 == 0 else ui.INK)
		var ink: Color = ui.PAPER if highlight else ui.MUTED
		ui.box(Rect2(p, Vector2(445, 35)), tint, 5)
		ui.label(p + Vector2(13, 23), "—" if row.retired else "%02d" % (i + 1), 15, ink, true)
		ui.draw_rect(
			Rect2(p + Vector2(52, 8), Vector2(4, 19)), ui.PAPER if highlight else row.color
		)
		ui.label(p + Vector2(73, 23), row.code, 16, ui.PAPER, true)
		ui.label(p + Vector2(145, 23), "#%d" % row.number, 14, ink)
		ui.label(p + Vector2(232, 23), "%d L" % row.laps, 14, ink)
		var value: String = ui.clock(row.score_ms * .001)
		if pending and not row.done:
			value = "Running"
		elif row.retired:
			value = row.status if row.status else "DNF"
		elif row.laps < field[0].laps:
			var lost := field[0].laps - row.laps
			value = "+%d LAP%s" % [lost, "S" if lost > 1 else ""]
		elif i:
			value = "+%.3f" % ((row.score_ms - field[0].score_ms) * .001)
		ui.draw_string(
			ui.bold, p + Vector2(283, 23), value, HORIZONTAL_ALIGNMENT_RIGHT, 147, 16, ui.PAPER
		)


static func finish_buttons(ui, at: Vector2):
	ui.chip(
		"restart", Rect2(at + Vector2(32, 595), Vector2(298, 55)), "Back to the grid    Enter", true
	)
	ui.chip("solo", Rect2(at + Vector2(342, 595), Vector2(191, 55)), "Solo practice")
	ui.chip("race", Rect2(at + Vector2(545, 595), Vector2(192, 55)), "Race replay")
	ui.chip("tour", Rect2(at + Vector2(749, 595), Vector2(192, 55)), "Tour    Esc")


static func summary_text(b: Standings) -> String:
	var ref: Standings.Entry = b.field[Standings.SEAT]
	var diff := b.player.score_ms - ref.score_ms
	if b.player.laps != b.distance:
		return "Completed %d of %d laps before taking the flag." % [b.player.laps, b.distance]
	return "Ferrari #16   ·   %+.3f s against Leclerc at the same distance" % (diff * .001)
