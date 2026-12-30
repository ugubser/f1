extends RefCounted
## A section is the same stretch of track in the lap review and the
## practice picker. Only repeated rolling starts count towards its best.
const Practice = preload("res://drive/corner_practice.gd")
const Trial = preload("res://drive/trial.gd")
const TrialHUD = preload("res://drive/trial_hud.gd")


static func sheet(ui, size: Vector2) -> Vector2:
	var origin: Vector2 = (ui.size - size) * .5
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), Color("040b17a8"))
	ui.box(Rect2(origin, size), ui.PANEL, 19)
	return origin


static func seconds(ms: int) -> String:
	return "%.3f" % (ms * .001) if ms else "—"


static func picker(ui, trial: Trial):
	var at := sheet(ui, Vector2(934, 594))
	var review: bool = trial and not trial.sections.is_empty()
	var selected: int = ui.view.selected_corner
	var section: Dictionary = ui.view.track.sections[selected]
	var heading := "Corner review" if review else "Choose a corner"
	var note := "Each attempt starts at speed. Practise the same approach, turn and exit."
	if trial and trial.fault_section >= 0:
		note = (
			"Your lap became invalid near %s. Choose a section to start a separate attempt."
			% trial.fault_name()
		)
	if review:
		note = "Times in seconds between the same two markers. Select a row to practise offline."
		if trial.online:
			note = "Estimated from track positions. A dash means a crossing could not be timed."
	ui.label(
		at + Vector2(32, 39),
		ui.view.track.title + ("     /     TIME TRIAL" if review else "     /     SOLO PRACTICE"),
		13,
		ui.GREEN,
		true
	)
	ui.label(at + Vector2(30, 82), heading, 32, ui.PAPER, true)
	ui.label(at + Vector2(32, 112), note, 15, ui.MUTED)
	var columns := ["TURNS", "SECTION", "LENGTH", "START", "BEST"]
	if review:
		columns = [
			"TURNS",
			"SECTION",
			"YOU",
			"LEC  %d" % trial.feed.reference.lap if trial.online else "PRIOR BEST",
			"DELTA"
		]
	for i in columns.size():
		ui.label(at + Vector2([48, 134, 294, 393, 512][i], 156), columns[i], 13, ui.MUTED, true)
	for i in ui.view.track.sections.size():
		var row := at + Vector2(32, 169 + i * 48)
		var rect := Rect2(row, Vector2(586, 43))
		ui.box(rect, Color("16473e") if selected == i else ui.SURFACE, 7)
		ui.button("corner/%d" % i, rect)
		var s: Dictionary = ui.view.track.sections[i]
		ui.label(row + Vector2(16, 28), s.turns, 15, ui.GREEN if selected == i else ui.MUTED, true)
		ui.label(row + Vector2(102, 28), s.name, 16, ui.PAPER, true)
		if review:
			var split := trial.sections[i]
			ui.label(row + Vector2(262, 28), seconds(split.x), 16, ui.PAPER, true)
			ui.label(row + Vector2(361, 28), seconds(split.y), 16, ui.MUTED)
			var diff := split.x - split.y
			var paired := split.x > 0 and split.y > 0
			var text := TrialHUD.delta(diff) if paired else "—"
			var tint: Color = TrialHUD.tint(ui, diff) if paired else ui.MUTED
			ui.label(row + Vector2(480, 28), text, 16, tint, true)
		else:
			var key := Practice.record_key(i, ui.view.controls)
			var best: int = ui.view.corner_records.get(key, {}).get("time_ms", 0)
			ui.label(row + Vector2(262, 28), "%d m" % (s.finish - s.start), 15, ui.PAPER)
			ui.label(row + Vector2(361, 28), "%d km/h" % s.kmh, 15, ui.MUTED)
			ui.label(
				row + Vector2(480, 28), seconds(best), 16, ui.GREEN if best else ui.MUTED, true
			)
	ui.box(Rect2(at + Vector2(636, 132), Vector2(266, 368)), ui.SURFACE, 12)
	ui.caption(
		Rect2(at + Vector2(636, 146), Vector2(266, 34)), section.turns + "    " + section.name, 19
	)
	ui.draw_set_transform(at + Vector2(769, 317), 0., Vector2.ONE * 1.57)
	ui.draw_track(selected)
	ui.draw_set_transform(Vector2.ZERO)
	var intro := "%d m    ·    %d km/h start" % [section.finish - section.start, section.kmh]
	ui.caption(Rect2(at + Vector2(636, 450), Vector2(266, 30)), intro, 15, ui.GREEN)
	ui.chip("choose", Rect2(at + Vector2(32, 520), Vector2(156, 46)), "Back    Esc")
	var hint := "Best this session with your current aids"
	if review:
		hint = (
			"Green is faster. Red is slower."
			if trial.reference_ms
			else "Set a second lap to compare times."
		)
		var i := Practice.biggest_loss(trial.sections)
		var loss := trial.sections[i].x - trial.sections[i].y
		if loss > 0 and trial.sections[i].y:
			hint = (
				"Biggest loss    ·    %s    %s s"
				% [ui.view.track.sections[i].name, TrialHUD.delta(loss)]
			)
	ui.label(at + Vector2(209, 549), hint, 14, ui.MUTED)
	ui.chip(
		"practise",
		Rect2(at + Vector2(636, 520), Vector2(266, 46)),
		"Practise this section    Enter",
		true
	)


static func timing(ui, p: Practice):
	var car = ui.view.car
	var at := Vector2(28, 26)
	ui.box(Rect2(at, Vector2(268, 119)), ui.DARK)
	var title: String = "%s    /    %s" % [p.section.turns, p.section.name.to_upper()]
	ui.label(at + Vector2(17, 26), title, 14, ui.GREEN, true)
	ui.label(at + Vector2(16, 66), ui.clock(car.running_time), 30, ui.PAPER, true)
	var remaining := ceili(maxf(0., p.section.finish - car.station))
	ui.draw_string(
		ui.bold,
		at + Vector2(171, 63),
		"%d m" % remaining,
		HORIZONTAL_ALIGNMENT_RIGHT,
		79,
		15,
		ui.MUTED
	)
	var progress := clampf(inverse_lerp(p.section.start, p.section.finish, car.station), 0., 1.)
	ui.draw_rect(Rect2(at + Vector2(18, 79), Vector2(232, 3)), ui.RAIL)
	ui.draw_rect(
		Rect2(at + Vector2(18, 79), Vector2(232 * progress, 3)),
		ui.GREEN if not p.reason else ui.AMBER
	)
	var text := "BEST     " + seconds(p.previous_ms) + " s" if p.previous_ms else "First attempt"
	if p.reason:
		text = "Invalid    ·    R to retry"
	elif is_finite(p.gap_ms):
		ui.draw_string(
			ui.bold,
			at + Vector2(149, 105),
			TrialHUD.delta(p.gap_ms) + " s",
			HORIZONTAL_ALIGNMENT_RIGHT,
			101,
			15,
			TrialHUD.tint(ui, p.gap_ms)
		)
	ui.label(at + Vector2(17, 105), text, 14, ui.AMBER if p.reason else ui.MUTED, true)


static func finish_card(ui, p: Practice, at: Vector2, release: String):
	ui.box(Rect2(at, Vector2(328, 74)), ui.DARK)
	ui.box(Rect2(at + Vector2(10, 10), Vector2(54, 54)), ui.SURFACE, 8)
	for y in 4:
		for x in 5:
			if (x + y) % 2 == 0:
				ui.draw_rect(Rect2(at + Vector2(17 + 8 * x, 21 + 8 * y), Vector2(8, 8)), ui.PAPER)
	var left := ceili(maxf(0., p.section.finish - ui.view.car.station))
	ui.label(at + Vector2(78, 30), "Section finish", 17, ui.PAPER, true)
	ui.draw_string(
		ui.bold, at + Vector2(227, 30), "%d m" % left, HORIZONTAL_ALIGNMENT_RIGHT, 84, 16, ui.GREEN
	)
	var speed := "Exit speed"
	if p.previous_ms and not p.reason:
		speed = "Best exit    %d km/h" % p.previous.speeds[2]
	if release:
		speed = "RELEASE   " + release
	ui.label(at + Vector2(78, 55), speed, 14, ui.GREEN if release else ui.MUTED, true)
	ui.draw_string(
		ui.font,
		at + Vector2(227, 55),
		"%d km/h" % roundi(ui.view.car.speed * 3.6),
		HORIZONTAL_ALIGNMENT_RIGHT,
		84,
		15,
		ui.PAPER
	)


static func comparisons(p: Practice) -> Array[String]:
	var text: Array[String] = ["", "", "", ""]
	if not p.previous_ms or p.reason:
		return text
	var before: float = p.previous.first_brake
	if is_finite(before) and is_finite(p.first_brake) and p.automatic == p.previous.automatic:
		var change := roundi(p.first_brake) - roundi(before)
		text[0] = "Same point"
		if change:
			text[0] = "%d m %s" % [absi(change), "earlier" if change > 0 else "later"]
	var speeds := [p.entry_kmh, p.lowest_kmh, p.exit_kmh]
	for i in speeds.size():
		var diff: int = speeds[i] - p.previous.speeds[i]
		text[1 + i] = "%+d km/h" % diff if diff else "Unchanged"
	return text


static func results(ui, p: Practice):
	var at := sheet(ui, Vector2(728, 458))
	var title: String = "%s    /    %s" % [p.section.turns, p.section.name.to_upper()]
	ui.label(
		at + Vector2(32, 42),
		ui.view.track.title + "     /     CORNER PRACTICE     /     " + title,
		14,
		ui.MUTED,
		true
	)
	var headline := "Session best" if p.improved else "Section complete"
	if p.reason:
		headline = "Invalid attempt"
	ui.label(at + Vector2(30, 98), headline, 33, ui.PAPER, true)
	var score := seconds(p.time_ms) + " s" if p.time_ms else "—"
	ui.draw_string(
		ui.bold,
		at + Vector2(451, 98),
		score,
		HORIZONTAL_ALIGNMENT_RIGHT,
		245,
		33,
		ui.AMBER if p.reason else ui.GREEN
	)
	var msg := "First clean run with these aids. Repeat to compare your time."
	var tint: Color = ui.MUTED
	if p.reason:
		msg = p.reason + "    ·    Attempt excluded from your best."
		tint = ui.AMBER
	elif p.previous_ms:
		var gap := p.time_ms - p.previous_ms
		msg = "%s s    ·    Previous best    %s s" % [TrialHUD.delta(gap), seconds(p.previous_ms)]
		tint = TrialHUD.tint(ui, gap)
	ui.label(at + Vector2(32, 134), msg, 16, tint, true)
	var brake := "No braking"
	if is_finite(p.first_brake):
		brake = (
			"%d m %s" % [roundi(absf(p.first_brake)), "before" if p.first_brake >= 0. else "after"]
		)
	var labels := [
		"AUTO BRAKE" if p.automatic else "FIRST BRAKE", "TURN ENTRY", "MIN SPEED", "EXIT"
	]
	var values := [brake]
	for kmh in [p.entry_kmh, p.lowest_kmh, p.exit_kmh]:
		values.append("%d km/h" % kmh if kmh >= 0 else "—")
	var changes := comparisons(p)
	for i in 4:
		var row := at + Vector2(32 + i * 168, 167)
		ui.box(Rect2(row, Vector2(159, 93)), ui.SURFACE, 9)
		ui.label(row + Vector2(14, 24), labels[i], 13, ui.MUTED, true)
		ui.label(row + Vector2(14, 54), values[i], 18, ui.PAPER, true)
		ui.label(row + Vector2(14, 78), changes[i], 14, TrialHUD.BLUE)
	var note := "Brake distance is measured from the first turn marker."
	if p.previous_ms and not p.reason:
		note = "Changes are relative to your previous best with these driving aids."
	ui.label(at + Vector2(32, 293), note, 15, ui.MUTED)
	var ready: bool = ui.view.controls.neutral()
	var prompt := (
		"Press R to repeat with the same start speed."
		if ready
		else "Centre the steering, return to idle and release the brake to retry."
	)
	if not ready and ui.view.controls.wheel:
		prompt = "Release the pedals to retry."
	if ui.view.controls.disconnected:
		prompt = "Controller disconnected. Reconnect it or use Setup to switch devices."
	ui.label(at + Vector2(32, 342), prompt, 16, ui.GREEN if ready else ui.AMBER, true)
	ui.chip("reset", Rect2(at + Vector2(32, 372), Vector2(187, 54)), "Retry    R", true)
	ui.chip("restart", Rect2(at + Vector2(230, 372), Vector2(130, 54)), "Setup   Esc")
	ui.chip("choose", Rect2(at + Vector2(371, 372), Vector2(176, 54)), "Other corners   P")
	ui.chip("trial", Rect2(at + Vector2(558, 372), Vector2(138, 54)), "Time trial")
