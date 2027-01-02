extends RefCounted
## Strategy controls are only drawn for the simulated race. Distances,
## temperatures and remaining laps refer to this run and its wear rate.
const Event = preload("res://drive/racing/event.gd")
const Course = preload("res://drive/racing/course.gd")
const Pit = preload("res://drive/racing/player_pit.gd")
const Stint = preload("res://drive/racing/stint.gd")
const RaceMessages = preload("res://drive/racing/messages.gd")


static func ring(ui, at: Vector2, compound: String, radius := 11.):
	ui.draw_circle(at, radius, ui.INK)
	ui.draw_arc(at, radius, 0., TAU, 40, Stint.COLORS[compound], 2.6, true)
	ui.caption(Rect2(at - Vector2(10, 10), Vector2(20, 20)), compound.left(1), 12)


static func sets(ui, at: Vector2, key: String, selected: String, enabled := true):
	var choices: Array = ui.view.interactive.sim.pit.compounds
	var wide := choices.size() == 3
	var step := 151 if wide else 90
	for i in choices.size():
		var rubber: String = choices[i]
		var active := selected == rubber
		var tint: Color = Stint.COLORS[rubber]
		var rect := Rect2(at + Vector2(i * step, 0), Vector2(step - (8 if wide else 5), 36))
		ui.box(rect, ui.INK.lerp(tint, .17) if active else ui.SURFACE, 7)
		if active:
			ui.draw_rect(Rect2(rect.position + Vector2(10, 33), Vector2(rect.size.x - 20, 2)), tint)
		ring(ui, rect.position + Vector2(27 if wide else 17, 18), rubber, 10.)
		ui.label(
			rect.position + Vector2(51 if wide else 34, 23),
			rubber.capitalize() if wide else ["Soft", "Med", "Hard", "Inter", "Wet"][i],
			15 if wide else 14,
			ui.PAPER if active else ui.MUTED,
			true
		)
		if enabled:
			ui.button(key + "/" + rubber, rect)


static func planner(ui, at: Vector2, pit: Pit):
	var lap := pit.requested
	var hint := pit.suggested_lap()
	var current := lap if lap else hint
	ui.label(at + Vector2(0, 23), "Planned stop", 15, ui.PAPER, true)
	for step in [-1, 1]:
		var target: int = current + step
		var rect := Rect2(at + Vector2(171 if step < 0 else 355, 0), Vector2(38, 36))
		var title := "−" if step < 0 else "+"
		if target > 0 and target < pit.distance:
			ui.chip("plan/%d" % target, rect, title)
		else:
			ui.box(rect, ui.INK, 7)
			ui.caption(rect, title, 14, ui.RAIL)
	ui.chip(
		"plan/%d" % (0 if lap else hint),
		Rect2(at + Vector2(215, 0), Vector2(134, 36)),
		"Lap %d   ·   Cancel" % lap if lap else "Plan lap %d" % hint,
		lap > 0
	)
	var info := "Optional   ·   P to call in" if not lap else "P to cancel on track"
	var tint: Color = ui.MUTED
	if pit.driver.row.ruling.used_rain_tyres:
		info = "Rain tyres   ·   Free choice"
		tint = ui.GREEN
	elif pit.driver.row.ruling.compulsory:
		var same := pit.driver.compound == pit.next_tyre
		info = "Change the next set" if same else "2 compounds required"
		if pit.next_tyre in Stint.RAIN:
			info = "2 slick types or rain tyres"
		tint = ui.AMBER if same or not lap else ui.GREEN
	ui.label(at + Vector2(411, 23), info, 14, tint, true)


static func assignments(ui, at: Vector2, event: Event):
	var bindings := event.buttons
	var info := "Assign wheel buttons" if ui.view.controls.wheel else "Assign joystick buttons"
	if bindings.binding:
		info = bindings.note if bindings.note else "Press a button or Delete to clear"
	ui.label(at + Vector2(0, 23), info, 14, ui.AMBER if bindings.binding else ui.MUTED)
	var wet := event.sim.weather.wet
	var step := 106 if wet else 151
	for i in 3 if wet else 2:
		var key: String = ["pit_button", "tyre_button", "advice_button"][i]
		var button: int = ui.view.controls.auxiliary(key)
		var title: String = ["Pit", "Tyres", "Advice"][i]
		title += "   ·   B%d" % button if button >= 0 else "   +"
		ui.chip(
			key,
			Rect2(
				at + Vector2(624 - (3 if wet else 2) * step + i * step, 0), Vector2(step - 8, 36)
			),
			title,
			bindings.binding == key
		)


static func hotkey(ui, key: String, default_key: String) -> String:
	var button: int = ui.view.controls.auxiliary(key)
	return "B%d" % button if button >= 0 else default_key


static func call_in(ui, rect: Rect2, pit: Pit):
	var can_call := pit.available_lap()
	if not can_call:
		ui.box(rect, ui.SURFACE, 7)
		ui.caption(rect, "Stop locked" if pit.locked else "Pits closed", 13, ui.MUTED)
		return
	var title := "Box L%d" % can_call if not pit.requested else "Cancel L%d" % pit.requested
	title += "   " + hotkey(ui, "pit_button", "P")
	ui.box(rect, Color("754212") if pit.requested else Color("16473e"), 7)
	ui.caption(rect, title, 13, ui.AMBER if pit.requested else ui.GREEN)
	ui.button("pit", rect)


static func running(ui, event: Event):
	var sim := event.sim
	var pit := sim.pit
	var rubber := sim.player.stint
	var at := Vector2(ui.size.x - 290., 77.)
	var controls := not pit.locked and pit.available_lap() > 0
	var color: Color = Stint.COLORS[rubber.compound]
	var health: Color = ui.GREEN if rubber.state() == "READY" else ui.AMBER
	if rubber.wear >= .9:
		health = ui.RED
	var height := 180 if controls else 138
	ui.box(Rect2(at, Vector2(262, height)), ui.DARK, 12)
	ring(ui, at + Vector2(27, 26), rubber.compound, 13.)
	ui.label(at + Vector2(51, 32), Stint.label(rubber.compound), 16, color, true)
	ui.draw_string(
		ui.bold,
		at + Vector2(140, 32),
		"%d°C" % roundi(rubber.temperature),
		HORIZONTAL_ALIGNMENT_RIGHT,
		105,
		17,
		ui.PAPER
	)
	var bar := Rect2(at + Vector2(16, 46), Vector2(230, 6))
	ui.box(bar, ui.RAIL, 3)
	bar.size.x *= 1. - rubber.wear
	if bar.size.x > .5:
		ui.draw_rect(bar, color)
	ui.label(
		at + Vector2(16, 73),
		"%.1f%% left  ·  %.1f%% worn" % [(1. - rubber.wear) * 100., rubber.wear * 100.],
		14, ui.PAPER, true
	)
	ui.draw_string(
		ui.bold, at + Vector2(124, 73), rubber.state(), HORIZONTAL_ALIGNMENT_RIGHT, 122, 14, health
	)
	var label := "Est. %.1f laps" % rubber.estimate_laps()
	if pit.requested and not pit.locked:
		label = "Box on lap %d" % pit.requested
	elif rubber.wear >= .75 and pit.available_lap():
		label = "Box this lap" if pit.available_lap() == sim.car.lap.number else "Box next lap"
	ui.label(
		at + Vector2(16, 93),
		label,
		13,
		ui.AMBER if pit.requested or rubber.wear >= .75 else ui.MUTED
	)
	var rate := rubber.rate_label()
	ui.draw_string(
		ui.bold, at + Vector2(130, 93), rate, HORIZONTAL_ALIGNMENT_RIGHT, 116, 13, ui.MUTED
	)
	if controls:
		var rect := Rect2(at + Vector2(11, 102), Vector2(109, 33))
		ui.box(rect, ui.SURFACE, 7)
		ring(ui, rect.position + Vector2(18, 16.5), pit.next_tyre, 10.)
		ui.label(
			rect.position + Vector2(36, 22),
			"Next  " + hotkey(ui, "tyre_button", "T"),
			13,
			ui.PAPER,
			true
		)
		ui.button("tyre", rect)
		call_in(ui, Rect2(at + Vector2(126, 102), Vector2(125, 33)), pit)
	RaceMessages.record(ui, event, at + Vector2(0, height - 35))
	var names := PackedStringArray()
	for row in event.board.order:
		if row.pit and not row.done and row != event.board.player:
			names.append(row.code)
	if names:
		var lane := Rect2(at + Vector2(0, height + 8), Vector2(262, 32))
		ui.box(lane, ui.DARK, 8)
		ui.caption(lane, "PIT    " + "   ".join(names.slice(0, 4)), 14, ui.AMBER)


static func exit_instruction(pit: Pit) -> String:
	if pit.driver.limit < 50.:
		return "Giving way to traffic"
	var side := "left" if pit.course.track.merge_lane < 0. else "right"
	return "Stay %s    ·    Steering returns at merge" % side


static func guidance(ui, pit: Pit):
	var at := Vector2(ui.size.x * .5 - 190., 26.)
	var title := "PIT ENTRY"
	var info := "Slow down    ·    Keep to the track"
	var tint: Color = ui.AMBER
	var path := pit.course.track.pit_path
	var metres := pit.course.pit_metres(pit.driver) if pit.in_lane else 0.
	var kmh := pit.course.track.pit_kmh
	if pit.driver.row.queued:
		title = "PIT START    /    %.1f s" % maxf(0., pit.driver.launch - pit.car.running_time)
		info = "Hold position until release"
	elif pit.launching:
		title = "PIT EXIT   /   %d m" % ceili(path.length - metres)
		info = exit_instruction(pit)
		if pit.driver.limit >= 50.:
			tint = ui.GREEN
			if pit.car.speed < 1.:
				title = "GO    /    PIT EXIT"
				info = "Release brake and apply throttle"
	elif pit.in_lane:
		if pit.driver.stopped:
			if pit.penalty_left > .000001:
				title = "PENALTY    %.1f s" % pit.penalty_left
				info = "Hold    ·    Crew waiting"
			elif pit.clear_to_go:
				title = "GO    /    %s" % Stint.label(pit.visit.departure)
				info = "Release brake and apply throttle"
				tint = ui.GREEN
			elif pit.visit.fitted:
				title = "HOLD    /    TRAFFIC"
				info = "Waiting for a gap in the pit lane"
			else:
				title = (
					"FITTING %s     %.1f s" % [Stint.label(pit.visit.departure), pit.service_left]
				)
				info = "Car held    ·    Release on green"
		elif pit.visit and not pit.visit.fitted:
			title = "BOX IN  %d m" % ceili(path.distance_at(pit.driver.box) - metres)
			info = (
				"Guided    ·    %d km/h limiter" % kmh
				if pit.limited
				else "Guided    ·    Limiter in %d m" % ceili(pit.course.limit_start - metres)
			)
		elif pit.limited:
			tint = ui.GREEN
			title = "GO    /    %s" % Stint.label(pit.visit.departure)
			info = (
				"%d km/h limiter    ·    %d m to exit line"
				% [kmh, ceili(pit.course.limit_end - metres)]
			)
		else:
			title = "PIT EXIT   /   %d m" % ceili(path.length - metres)
			info = exit_instruction(pit)
		if not pit.driver.stopped and pit.car.speed < 1. and pit.driver.limit > 1.:
			info = "Release brake and apply throttle"
	ui.box(Rect2(at, Vector2(380, 78)), ui.DARK, 12)
	ui.caption(Rect2(at + Vector2(0, 6), Vector2(380, 34)), title, 22, tint)
	ui.caption(Rect2(at + Vector2(0, 40), Vector2(380, 28)), info, 15)
	var bar := Rect2(at + Vector2(16, 69), Vector2(348, 3))
	ui.draw_rect(bar, ui.RAIL)
	if pit.driver.row.queued:
		bar.size.x *= clampf(pit.car.running_time / pit.driver.launch, 0., 1.)
	else:
		bar.size.x *= clampf(metres / path.length, 0., 1.)
	ui.draw_rect(bar, tint)


static func history(event: Event) -> String:
	var sim := event.sim
	var stops := sim.player.visits
	var compact := stops > 2
	var text := sim.start_tyre.left(1) if compact else Stint.label(sim.start_tyre).capitalize()
	var total := 0.
	var service := 0.
	for visit in sim.pit.visits:
		if not visit.fitted:
			continue
		if compact:
			text += " → L%d %s" % [visit.lap, visit.departure.left(1)]
		else:
			text += "   →   L%d %s" % [visit.lap, Stint.label(visit.departure).capitalize()]
		if visit.out_time > 0.:
			total += visit.out_time - visit.in_time
		if visit.release_time > 0.:
			service += visit.release_time - visit.box_time
	if not stops:
		return "No stops    ·    %s    ·    %d%% left" % [text, sim.player.stint.remaining]
	if text.length() >= 42:
		text = (
			"%s   →   …   →   %s" % [sim.start_tyre.capitalize(), sim.player.compound.capitalize()]
		)
	return (
		"%s    ·    %d %s    ·    %.2f s in lane    ·    %.2f s stationary"
		% [text, stops, "stop" if stops == 1 else "stops", total, service]
	)
