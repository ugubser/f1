extends RefCounted
## Only the timing rows and light sequence are shared with the recording.
## Keep simulated contact, strategy, selection and results clearly labelled.
const Event = preload("res://drive/racing/event.gd")
const Course = preload("res://drive/racing/course.gd")
const Tower = preload("res://drive/race_hud.gd")
const Stint = preload("res://drive/racing/stint.gd")
const Strategy = preload("res://drive/racing/strategy_hud.gd")
const PACE := [
	"Club suits Guided steering and Early braking.",
	"Sport carries more speed through the corners.",
	"GP targets the field’s 2024 race pace."
]


static func incidents(event: Event, include_laps := false) -> String:
	var count := event.sim.contact.count
	var b := event.board
	var labels := PackedStringArray(
		[
			"1 contact" if count == 1 else "%d contacts" % count,
			"1 recovery" if b.recoveries == 1 else "%d recoveries" % b.recoveries
		]
	)
	if include_laps:
		labels.append(
			"1 invalid lap" if b.invalid_laps == 1 else "%d invalid laps" % b.invalid_laps
		)
	return "    ·    ".join(labels)


static func setup(ui, event: Event):
	var sim := event.sim
	var b := event.board
	var level := sim.course.level
	var rubber := sim.player.stint
	var pit := sim.pit
	var settings: bool = not ui.view.started
	var options: bool = not ui.view.controls.keyboard and ui.view.controls.ready()
	var height := 221 if b.distance == 1 else 308
	if not settings:
		height = 228
	var buttons := options and b.distance > 1
	if buttons:
		height += 46
	var at := Vector2(ui.size.x - 700., ui.size.y - 34. - height)
	ui.box(Rect2(at, Vector2(660, height)), ui.PANEL, 17)
	ui.label(at + Vector2(22, 29), "INTERACTIVE     /     MONZA  2024", 13, ui.GREEN, true)
	ui.label(at + Vector2(437, 29), "OFFLINE    ·    CONTACT ON", 13, ui.AMBER, true)
	if buttons:
		Strategy.assignments(ui, at + Vector2(22, height - 53), event)
	if not settings:
		paused(ui, at, event)
		return
	ui.label(at + Vector2(22, 70), "Race distance", 15, ui.PAPER, true)
	for i in 4:
		var laps: int = Stint.DISTANCES[i]
		ui.chip(
			"distance/%d" % laps,
			Rect2(at + Vector2(193 + i * 113, 47), Vector2(104, 36)),
			["1 lap", "3 laps", "10 laps", "Full · 53"][i],
			b.distance == laps
		)
	ui.label(at + Vector2(22, 114), "Rival pace", 15, ui.PAPER, true)
	for i in 3:
		ui.chip(
			"pace/%d" % i,
			Rect2(at + Vector2(193 + i * 151, 91), Vector2(143, 36)),
			Course.LEVELS[i],
			level == i
		)
	ui.label(at + Vector2(22, 158), "Starting tyres", 15, ui.PAPER, true)
	Strategy.sets(ui, at + Vector2(193, 135), "start_set", rubber.compound)
	var note: String = PACE[level]
	if b.distance > 1:
		ui.label(at + Vector2(22, 202), "Next set     T", 15, ui.PAPER, true)
		Strategy.sets(ui, at + Vector2(193, 179), "next_set", pit.next_tyre)
		Strategy.planner(ui, at + Vector2(22, 223), pit)
		var rate := "5.3× wear" if b.distance == Stint.SHORT else "1× wear"
		note = (
			"%s    ·    %s ≈ %.1f laps    ·    Guided pit lane"
			% [rate, rubber.compound.capitalize(), rubber.estimate_laps()]
		)
		if ui.hover.begins_with("pace/"):
			note = PACE[int(ui.hover.right(1))]
		if ui.hover.begins_with("next_set/") or ui.hover.begins_with("start_set/"):
			var choice: String = ui.hover.get_slice("/", 1)
			note = (
				"%s    ·    %s ≈ %.1f laps to wear out at typical pace"
				% [rate, choice.capitalize(), Stint.LIFE[choice] / rubber.wear_rate]
			)
	var bottom := 287 if b.distance > 1 else 199
	ui.label(at + Vector2(22, bottom), note, 14, ui.MUTED)
	ui.label(at + Vector2(500, bottom), "P4    ·    19 rivals", 14, ui.PAPER, true)


static func paused(ui, at: Vector2, event: Event):
	var b := event.board
	var sim := event.sim
	var pit := sim.pit
	ui.label(
		at + Vector2(22, 69),
		"P%d    ·    Lap %d / %d" % [b.position, ui.view.car.lap.number, b.distance],
		24,
		ui.PAPER,
		true
	)
	ui.label(
		at + Vector2(22, 99),
		(
			ui.clock(ui.view.car.running_time)
			+ "    ·    "
			+ Course.LEVELS[sim.course.level]
			+ " pace"
		),
		15,
		ui.MUTED
	)
	ui.chip("restart", Rect2(at + Vector2(411, 48), Vector2(227, 48)), "Back to starting grid")
	if b.distance == 1:
		ui.label(at + Vector2(22, 149), incidents(event), 15, ui.MUTED)
	else:
		Strategy.call_in(ui, Rect2(at + Vector2(22, 118), Vector2(155, 36)), pit)
		Strategy.sets(ui, at + Vector2(193, 118), "next_set", pit.next_tyre, not pit.locked)
	var rubber := sim.player.stint
	Strategy.ring(ui, at + Vector2(35, 189), rubber.compound)
	var info := (
		"%d%% left   ·   %d°C   ·   %d stops"
		% [rubber.remaining, roundi(rubber.temperature), sim.player.visits]
	)
	if b.distance > 1:
		info += (
			"    ·    Next set   " + pit.next_tyre.capitalize()
			if not pit.locked
			else "    ·    Pit lane"
		)
	ui.label(at + Vector2(58, 194), info, 15, ui.PAPER, true)


static func timing(ui, event: Event):
	Tower.classification(ui, event.board)
	var at := Vector2(28, 26)
	ui.label(at + Vector2(16, 276), "Interactive   ·   Contact on", 14, ui.GREEN, true)
	var count := event.sim.contact.count
	var info: String = Course.LEVELS[event.sim.course.level] + " pace   ·   "
	info += "1 contact" if count == 1 else "%d contacts" % count
	ui.label(at + Vector2(16, 295), info, 13, ui.MUTED)
	Strategy.running(ui, event)


static func proximity(ui, event: Event):
	if event.sim.pit.locked:
		Strategy.guidance(ui, event.sim.pit)
	var hit := event.sim.contact
	if event.sim.time - hit.last_time < 1.45:
		var rect := Rect2(ui.size.x * .5 - 116., ui.size.y - 96., 232., 45.)
		ui.box(rect, Color("a33021"), 10)
		ui.caption(rect, "CONTACT    /    " + hit.last_code, 16)
	for direction in [-1, 1]:
		if not (event.alert_left if direction < 0 else event.alert_right):
			continue
		# Put the warning just inside the edge. It stays on the driver's
		# side even if the player is between the two virtual mirror crops.
		var side: int = -direction if ui.view.views.rear else direction
		var pos := Vector2(43. if side < 0 else ui.size.x - 43., ui.size.y * .545)
		ui.box(Rect2(pos - Vector2(23, 35), Vector2(46, 70)), ui.DARK, 11)
		ui.draw_polyline(
			[
				pos + Vector2(-7 * side, -17),
				pos + Vector2(7 * side, 0),
				pos + Vector2(-7 * side, 17)
			],
			ui.AMBER,
			5.,
			true
		)


static func results(ui, event: Event):
	var at: Vector2 = (ui.size - Vector2(974, 684)) * .5
	var b := event.board
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), Color("030a1794"))
	ui.box(Rect2(at, Vector2(974, 684)), ui.PANEL, 22)
	ui.label(
		at + Vector2(32, 49),
		"INTERACTIVE    /    MONZA  2024    /    SIMULATED RESULT",
		15,
		ui.GREEN,
		true
	)
	var status := "FINISHED" if event.sim.finished else "FINISHING   %d / 20" % b.classified
	ui.draw_string(
		ui.bold,
		at + Vector2(680, 49),
		status,
		HORIZONTAL_ALIGNMENT_RIGHT,
		260,
		15,
		ui.PAPER if event.sim.finished else ui.AMBER
	)
	ui.label(
		at + Vector2(30, 100),
		"P%d    ·    %s" % [b.position, ui.clock(b.player.end_ms * .001)],
		34,
		ui.PAPER,
		true
	)
	var detail := (
		"Ferrari #16    ·    Started P4    ·    %s pace    ·    "
		% Course.LEVELS[event.sim.course.level]
	)
	detail += "1 lap" if b.distance == 1 else "%d of %d laps" % [b.player.laps, b.distance]
	if b.distance == Stint.SHORT:
		detail += "    ·    5.3× wear"
	ui.label(at + Vector2(32, 134), detail, 16, ui.MUTED)
	Tower.results_table(ui, at, b.order, not event.sim.finished)
	var note := incidents(event, true)
	if b.distance in [Stint.SHORT, Stint.FULL]:
		var visits := 0
		for rival in event.sim.rivals:
			visits += rival.visits
		note += "    ·    %d rival pit stops" % visits
	ui.label(at + Vector2(33, 552), Strategy.history(event), 15, ui.PAPER, true)
	ui.label(at + Vector2(33, 576), note, 14, ui.MUTED)
	Tower.finish_buttons(ui, at)
