extends RefCounted
## Only the timing rows and light sequence are shared with the recording.
## Keep simulated contact, strategy, selection and results clearly labelled.
const Event = preload("res://drive/racing/event.gd")
const Roster = preload("res://drive/racing/roster.gd")
const Course = preload("res://drive/racing/course.gd")
const Tower = preload("res://drive/race_hud.gd")
const Stint = preload("res://drive/racing/stint.gd")
const Strategy = preload("res://drive/racing/strategy_hud.gd")
const Ruling = preload("res://drive/racing/ruling.gd")
const Director = preload("res://drive/racing/director.gd")
const RaceMessages = preload("res://drive/racing/messages.gd")
const Classification = preload("res://drive/racing/classification.gd")
const Weather = preload("res://drive/racing/weather.gd")
const Forecast = preload("res://drive/racing/weather_hud.gd")
const PACE := [
	"Club suits Guided steering and Early braking.",
	"Sport suits Guided steering and Light braking.",
	"GP is the fastest field. Carry speed through the corners."
]
const RULES := [
	"Warnings only. Tyre changes are optional at all distances.",
	"Three track warnings. Use two slick types or rain tyres at 10+ laps.",
	"One track warning. Clear rear impacts cost 10 seconds."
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


static func race_title(ui) -> String:
	if ui.view.weekend:
		var tag := "Sprint" if ui.view.interactive.sim.sprint else "Grand Prix"
		return ("R%d  " % (ui.view.round_index + 1) if ui.view.championship else "") + tag
	if ui.view.championship:
		return "Campaign R%d" % (ui.view.round_index + 1)
	return "Single Race"


static func setup(ui, event: Event):
	var sim := event.sim
	var b := event.board
	var level := sim.course.level
	var rubber := sim.player.stint
	var pit := sim.pit
	var settings: bool = not ui.view.started
	var options: bool = not ui.view.controls.keyboard and ui.view.controls.ready()
	var height := 331 if b.distance == 1 else 413
	if not settings:
		height = 350 if sim.weather.enabled else 252
	var buttons := options and b.distance > 1
	if buttons:
		height += 46
	var at := Vector2(ui.size.x - 700., ui.size.y - 34. - height)
	ui.box(Rect2(at, Vector2(660, height)), ui.PANEL, 17)
	ui.label(
		at + Vector2(22, 29),
		(
			"%s     /     %s  %d     /     %s"
			% [
				race_title(ui).to_upper(),
				sim.course.track.title,
				sim.course.track.roster.year,
				sim.player.spec.code
			]
		),
		13,
		ui.GREEN,
		true
	)
	ui.label(
		at + Vector2(437, 29),
		Course.CarSpec.NAMES[sim.performance].to_upper() + "   ·   CONTACT ON",
		13,
		ui.AMBER,
		true
	)
	if buttons:
		Strategy.assignments(ui, at + Vector2(22, height - 53), event)
	if not settings:
		paused(ui, at, event)
		return
	if ui.view.championship or ui.view.weekend:
		round_setup(ui, at, event)
	else:
		choices(
			ui,
			at + Vector2(22, 43),
			"Race distance",
			"distance",
			["1 lap", "3 laps", "10 laps", "Full · %d" % b.full],
			b.distance
		)
		choices(ui, at + Vector2(22, 84), "Rival pace", "pace", Course.LEVELS, level)
		choices(ui, at + Vector2(22, 125), "Race rules", "rules", Ruling.LEVELS, sim.rules)
		choices(
			ui, at + Vector2(22, 166), "Flag drill", "drill", Director.DRILLS, sim.control.drill
		)
		choices(ui, at + Vector2(22, 207), "Weather", "weather", Weather.NAMES, sim.preset)
	ui.label(at + Vector2(22, 271), "Starting tyres", 15, ui.PAPER, true)
	Strategy.sets(ui, at + Vector2(193, 248), "start_set", rubber.compound)
	var note: String = PACE[level]
	if b.distance > 1:
		ui.label(at + Vector2(22, 312), "Next set     T", 15, ui.PAPER, true)
		Strategy.sets(ui, at + Vector2(193, 289), "next_set", pit.next_tyre)
		Strategy.planner(ui, at + Vector2(22, 330), pit)
		var rate := rubber.rate_label()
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
				% [
					rate,
					choice.capitalize(),
					Stint.LIFE[choice] * rubber.life_scale / rubber.wear_rate
				]
			)
	if ui.hover.begins_with("weather/") or (sim.weather.enabled and not ui.hover):
		var choice := int(ui.hover.right(1)) if ui.hover else sim.preset
		note = Weather.HINTS[choice]
		if choice == Weather.Mode.SHOWERS and b.distance == Stint.SHORT:
			note = "Dry start    ·    L4 rain    ·    L6 heavy rain    ·    L8 drying"
	elif ui.hover.begins_with("rules/"):
		note = RULES[int(ui.hover.right(1))]
	elif ui.hover.begins_with("drill/") or (sim.control.drill and not ui.hover):
		var mode := int(ui.hover.right(1)) if ui.hover else sim.control.drill
		note = [
			"Race control responds to incidents and weather.",
			"Lap 1 drill    ·    Yellow, virtual safety car, then green.",
			"Lap 1 drill    ·    Form up and restart at the line.",
			"Lap 1 drill    ·    Stop, hold, then follow the safety car."
		][mode]
	var bottom := 393 if b.distance > 1 else 311
	ui.label(at + Vector2(22, bottom), note, 14, ui.MUTED)
	ui.label(
		at + Vector2(500, bottom),
		"%s   ·   %d rivals" % [Roster.start_label(sim.player.spec), sim.rivals.size()],
		14,
		ui.PAPER,
		true
	)


static func points_text(amount: int) -> String:
	return "1 pt" if amount == 1 else "%d pts" % amount


static func round_setup(ui, at: Vector2, event: Event):
	var s = ui.view.championship
	var sim := event.sim
	var field := sim.course.track.roster
	var pos := at + Vector2(22, 49)
	ui.box(Rect2(pos, Vector2(616, 180)), ui.SURFACE, 11)
	var number := sim.player.number
	var title := "Season opener" if s else field.driver_name(number)
	var details := (
		"%s    /    %s" % [field.team(number), field.driver_name(field.teammate(number).number)]
	)
	if s and s.scored:
		var driver = s.table.drivers[s.player]
		var team = s.table.teams[s.info.team]
		title = "P%d   ·   %s" % [driver.rank, points_text(driver.points)]
		details = "%s    ·    P%d    ·    %s" % [team.name, team.rank, points_text(team.points)]
	ui.label(pos + Vector2(16, 37), title, 23, ui.PAPER, true)
	ui.label(pos + Vector2(17, 67), details, 16, ui.MUTED)
	ui.caption(
		Rect2(pos + Vector2(416, 15), Vector2(182, 50)),
		"Start    /    " + Roster.start_label(sim.player.spec),
		19,
		ui.GREEN
	)
	ui.draw_rect(Rect2(pos + Vector2(16, 84), Vector2(584, 1)), ui.RAIL)
	var distance := event.board.distance
	var plan := (
		"%s   ·   %s   ·   %s pace   ·   %s rules"
		% [
			"1 lap" if distance == 1 else "%d laps" % distance,
			Weather.NAMES[sim.preset],
			Course.LEVELS[sim.course.level],
			Ruling.LEVELS[sim.rules]
		]
	)
	ui.label(pos + Vector2(17, 118), plan, 17, ui.PAPER, true)
	var note := "Points for the first ten. Fastest lap adds one in the top ten."
	if sim.sprint:
		note = "Sprint points for the first eight. No bonus or required pit stop."
	elif sim.player.row.ruling.compulsory:
		note = "Use two different slick compounds unless you race on rain tyres."
	ui.label(pos + Vector2(17, 151), note, 15, ui.MUTED)


static func choices(ui, at: Vector2, title: String, key: String, labels: Array, selection: int):
	ui.label(at + Vector2(0, 23), title, 15, ui.PAPER, true)
	var step := roundi(452. / labels.size())
	for i in labels.size():
		var value: int = ui.view.track.distances[i] if key == "distance" else i
		var rect := Rect2(at + Vector2(171 + i * step, 0), Vector2(step - 8, 35))
		ui.chip("%s/%d" % [key, value], rect, labels[i], value == selection)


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
	var rule := b.player.ruling
	var status: String = Ruling.LEVELS[sim.rules] + "    ·    " + rule.summary()
	if rule.need_change:
		status += "    ·    Change compound"
	elif rule.used_rain_tyres:
		status += "    ·    Rain tyres used"
	if sim.control.phase != Director.Phase.GREEN:
		status += "    ·    " + Director.TITLES[sim.control.phase]
	ui.label(at + Vector2(22, 225), status, 14, ui.MUTED)
	if sim.weather.enabled:
		Forecast.paused(ui, at + Vector2(22, 242), event)


static func timing(ui, event: Event):
	Tower.classification(ui, event.board)
	var at := Vector2(28, 26)
	var sim := event.sim
	ui.label(
		at + Vector2(16, 276),
		"%s  ·  %s" % [race_title(ui), sim.player.spec.code],
		13,
		ui.GREEN,
		true
	)
	ui.draw_string(
		ui.bold,
		at + Vector2(150, 276),
		Course.CarSpec.NAMES[sim.performance],
		HORIZONTAL_ALIGNMENT_RIGHT,
		78,
		13,
		ui.GREEN
	)
	var count := sim.contact.count
	var info: String = Course.LEVELS[sim.course.level] + "  ·  "
	info += "1 contact" if count == 1 else "%d contacts" % count
	ui.label(at + Vector2(16, 295), info, 13, ui.MUTED)
	# Draw the applied drag relief, including its lateral fade. A car in
	# sight alone should never trigger the indicator.
	if sim.car.wake >= .025:
		ui.label(at + Vector2(159, 295), "TOW", 12, ui.GREEN, true)
		ui.draw_rect(Rect2(at + Vector2(192, 287), Vector2(36, 6)), ui.RAIL)
		ui.draw_rect(Rect2(at + Vector2(192, 287), Vector2(36 * sim.car.wake, 6)), ui.GREEN)
	Strategy.running(ui, event)
	if event.sim.weather.enabled:
		Forecast.running(ui, event)


static func proximity(ui, event: Event):
	if not event.waiting() and event.sim.pit.locked and not RaceMessages.stopping(event):
		Strategy.guidance(ui, event.sim.pit)
	RaceMessages.flag(ui, event)
	var hit := event.sim.contact
	if event.sim.time - hit.last_time < 1.45:
		var rect := Rect2(ui.size.x * .5 - 116., ui.size.y - 96., 232., 45.)
		ui.box(rect, Color("a33021"), 10)
		ui.caption(rect, "CONTACT    /    " + hit.last_code, 16)
	else:
		RaceMessages.engineer(ui, event)
	for direction in [-1, 1]:
		if not (event.alert_left if direction < 0 else event.alert_right):
			continue
		# Put the warning just inside the edge. It stays on the driver's
		# side even if the player is between the two virtual mirror crops.
		var side: int = -direction if ui.view.views.rear else direction
		var pos := Vector2(43. if side < 0 else ui.size.x - 43., ui.size.y * .545)
		if side < 0 and event.sim.weather.enabled and not ui.view.clean:
			pos.x = 298.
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
		(
			"%s    /    %s  %d    /    %d LAP%s    /    SIMULATED"
			% [
				race_title(ui).to_upper(),
				event.sim.course.track.title,
				event.sim.course.track.roster.year,
				b.distance,
				"" if b.distance == 1 else "S"
			]
		),
		15,
		ui.GREEN,
		true
	)
	var status := "FINISHED" if event.sim.finished else "FINISHING   %d / 20" % b.classified
	if ui.view.championship and event.sim.finished:
		status = (
			"NOT SAVED"
			if ui.view.pending_result
			else ("SPRINT SAVED" if event.sim.sprint else "ROUND SAVED")
		)
	ui.draw_string(
		ui.bold,
		at + Vector2(680, 49),
		status,
		HORIZONTAL_ALIGNMENT_RIGHT,
		260,
		15,
		ui.PAPER if event.sim.finished else ui.AMBER
	)
	Classification.draw(ui, at, event)
	var note := incidents(event, true)
	if event.sim.weather.enabled:
		note = Weather.NAMES[event.sim.preset] + "    ·    " + note
	if b.distance in [Stint.SHORT, b.full]:
		var visits := 0
		for rival in event.sim.rivals:
			visits += rival.visits
		note += "    ·    %d rival pit stops" % visits
	ui.label(at + Vector2(33, 552), Strategy.history(event), 15, ui.PAPER, true)
	ui.label(at + Vector2(33, 576), note, 14, ui.MUTED)
	if ui.view.championship or ui.view.weekend:
		round_result(ui, at + Vector2(32, 595))
		return
	ui.chip("restart", Rect2(at + Vector2(32, 595), Vector2(280, 55)), "Race again    Enter", true)
	ui.chip("single_race", Rect2(at + Vector2(324, 595), Vector2(205, 55)), "New race")
	ui.chip("start", Rect2(at + Vector2(541, 595), Vector2(194, 55)), "Start menu    F3")
	ui.chip("tour", Rect2(at + Vector2(747, 595), Vector2(194, 55)), "Tour    Esc")


static func round_result(ui, p: Vector2):
	var drive = ui.view
	var target := "weekend" if drive.weekend else "campaign"
	if drive.pending_result:
		if drive.save_error:
			ui.label(p + Vector2(0, 15), drive.save_error, 15, ui.AMBER, true)
			ui.chip(
				target, Rect2(p + Vector2(0, 25), Vector2(240, 41)), "Retry save    Enter", true
			)
			var label := "Confirm discard    Esc" if drive.discard_prompt else "Discard result…"
			ui.chip("discard", Rect2(p + Vector2(255, 25), Vector2(265, 41)), label)
		else:
			ui.label(p + Vector2(0, 34), "Waiting for the final classification…", 17, ui.AMBER)
		return
	var s = drive.championship
	var sprint: bool = drive.interactive.sim.sprint
	var you: Dictionary
	if drive.weekend:
		you = drive.weekend.sprint.player if sprint else drive.weekend.race.player
	else:
		you = s.results[drive.round_index].player
	var points := "+" + points_text(you.points)
	if you.bonus:
		points += "  ·  Fastest lap"
	var title := "Weekend    Enter" if drive.weekend else "Season overview    Enter"
	ui.chip(target, Rect2(p, Vector2(277, 55)), title, true)
	ui.label(p + Vector2(308, 19), points, 18, ui.GREEN, true)
	var detail := "Grand Prix qualifying next" if sprint else "Weekend complete"
	if s:
		var rank = s.table.drivers[s.player]
		detail = "Championship    ·    P%d    ·    %s" % [rank.rank, points_text(rank.points)]
	ui.label(p + Vector2(308, 46), detail, 16, ui.PAPER)
	ui.chip("start", Rect2(p + Vector2(715, 0), Vector2(194, 55)), "Start menu    F3")
