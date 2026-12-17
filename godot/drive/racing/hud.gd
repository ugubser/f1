extends RefCounted
## Only the timing rows and light sequence are shared with the recording.
## Keep simulated contact, strategy, selection and results clearly labelled.
const Event = preload("res://drive/racing/event.gd")
const Course = preload("res://drive/racing/course.gd")
const Tower = preload("res://drive/race_hud.gd")
const Standings = preload("res://drive/standings.gd")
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
	var at := Vector2(ui.size.x - 700., ui.size.y - 222.)
	var b := event.board
	var level := event.sim.course.level
	ui.box(Rect2(at, Vector2(660, 188)), ui.PANEL, 17)
	ui.label(at + Vector2(22, 29), "INTERACTIVE     /     MONZA  2024", 13, ui.GREEN, true)
	ui.label(at + Vector2(437, 29), "OFFLINE    ·    CONTACT ON", 13, ui.AMBER, true)
	if ui.view.started:
		ui.label(
			at + Vector2(22, 75),
			"P%d    ·    Lap %d / %d" % [b.position, ui.view.car.lap.number, b.distance],
			26,
			ui.PAPER,
			true
		)
		ui.label(at + Vector2(22, 109), "Race time     " + ui.clock(ui.view.car.running_time), 16)
		ui.label(
			at + Vector2(22, 155),
			Course.LEVELS[level] + " pace    ·    " + incidents(event),
			15,
			ui.MUTED
		)
		ui.chip("restart", Rect2(at + Vector2(406, 66), Vector2(232, 49)), "Back to starting grid")
		return
	ui.label(at + Vector2(22, 71), "Race distance", 15, ui.PAPER, true)
	ui.label(at + Vector2(22, 116), "Rival pace", 15, ui.PAPER, true)
	for i in 3:
		var x := 174 + i * 150
		var laps: int = Standings.DISTANCES[i]
		ui.chip(
			"distance/%d" % laps,
			Rect2(at + Vector2(x, 47), Vector2(142, 36)),
			["1 lap", "3 laps", "Full  ·  53 laps"][i],
			b.distance == laps
		)
		ui.chip(
			"pace/%d" % i,
			Rect2(at + Vector2(x, 92), Vector2(142, 36)),
			Course.LEVELS[i],
			level == i
		)
	var note: String = PACE[level]
	if b.distance == 53:
		note = "Rivals make scheduled stops. The player pit lane is closed."
	ui.label(at + Vector2(22, 163), note, 14, ui.MUTED)
	ui.label(at + Vector2(489, 163), "P4   ·   19 AI rivals", 14, ui.PAPER, true)


static func timing(ui, event: Event):
	Tower.classification(ui, event.board)
	var at := Vector2(28, 26)
	ui.label(at + Vector2(16, 276), "Interactive   ·   Contact on", 14, ui.GREEN, true)
	var count := event.sim.contact.count
	var info: String = Course.LEVELS[event.sim.course.level] + " pace   ·   "
	info += "1 contact" if count == 1 else "%d contacts" % count
	ui.label(at + Vector2(16, 295), info, 13, ui.MUTED)
	var in_lane := []
	for row in event.board.order:
		if row.pit and not row.done:
			in_lane.append(row.code)
	if in_lane:
		var rect := Rect2(ui.size.x - 250., 79, 222, 36)
		ui.box(rect, ui.DARK, 9)
		ui.caption(rect, "PIT    " + "   ".join(in_lane.slice(0, 4)), 14, ui.AMBER)


static func proximity(ui, event: Event):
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
	ui.label(at + Vector2(32, 134), detail, 16, ui.MUTED)
	Tower.results_table(ui, at, b.order, not event.sim.finished)
	var note := incidents(event, true)
	if b.distance == 53:
		var visits := 0
		for rival in event.sim.rivals:
			visits += rival.visits
		note += "    ·    %d rival pit stops" % visits
	ui.label(at + Vector2(33, 562), note, 15, ui.MUTED)
	Tower.finish_buttons(ui, at)
