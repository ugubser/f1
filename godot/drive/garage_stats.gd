extends RefCounted
## The same controlled laps inform the garage and qualifying. Always compare
## with the neutral car on the same road, tyres and assistance settings.
const Plan = preload("res://drive/single_race.gd")
const CarSpec = Plan.CarSpec
const Timing = Plan.Weekend.Timing
const PLATE := Color("101a29f5")
const RULE := Color("344458")
const METRICS := ["Power", "Top speed", "Corner grip", "Braking"]


static func lap(plan: Plan, chassis := "") -> int:
	var mode := CarSpec.Mode.TEAMS if chassis else CarSpec.Mode.EQUAL
	return Timing.reference_ms(plan.roster.id, chassis, mode, plan.pace)


static func controls(plan: Plan) -> String:
	return "Guided + Light" if plan.pace else "Guided + Early"


static func percent(delta: float) -> String:
	# A sub-hundredth difference can round to zero in either direction.
	return "0.00%" if roundi(delta * 100.) == 0 else "%+.2f%%" % delta


static func right(ui, p: Vector2, width: int, text: String, size: int, tint: Color):
	ui.draw_string(ui.bold, p, text, HORIZONTAL_ALIGNMENT_RIGHT, width, size, tint)


static func summary(ui, at: Vector2, plan: Plan):
	var frame: String = plan.roster.drivers[plan.number].chassis
	var matched := plan.performance != CarSpec.Mode.TEAMS
	var ms := lap(plan, "" if matched else frame)
	var label := "DRY TEST   /   SOFT"
	ui.label(at + Vector2(28, 399), label, 13, ui.MUTED, true)
	ui.label(at + Vector2(176, 400), ui.clock(ms * .001), 18, ui.PAPER, true)
	right(
		ui,
		at + Vector2(301, 399),
		362,
		controls(plan) + "     ·     " + CarSpec.NAMES[plan.performance],
		14,
		ui.MUTED
	)


static func bar(ui, p: Vector2, value: float, width: int, tint: Color):
	# The centre mark always means parity, including for negative deltas.
	ui.draw_rect(Rect2(p - Vector2(width, 2), Vector2(2 * width, 4)), RULE)
	var amount := clampf(value, -1., 1.) * width
	if absf(amount) >= .5:
		ui.draw_rect(Rect2(p + Vector2(minf(0., amount), -3), Vector2(absf(amount), 6)), tint)
	ui.draw_rect(Rect2(p - Vector2(1, 7), Vector2(2, 14)), ui.MUTED)


static func characteristics(ui, p: Vector2, plan: Plan):
	ui.box(Rect2(p, Vector2(451, 223)), PLATE, 12)
	if not plan.number:
		ui.label(p + Vector2(23, 85), "No seat selected", 21, ui.PAPER, true)
		ui.label(p + Vector2(23, 120), "Choose a driver to see the team’s strengths.", 16, ui.MUTED)
		return
	var car: Dictionary = plan.roster.drivers[plan.number]
	var spec := CarSpec.new(plan.roster.id, car.chassis, CarSpec.Mode.TEAMS)
	var accent := Color(car.color).lightened(.16)
	ui.label(p + Vector2(23, 36), plan.roster.team(plan.number), 20, accent, true)
	right(ui, p + Vector2(251, 35), 177, "vs. equal car", 15, ui.MUTED)
	var values := [spec.power, spec.straight, spec.corner, spec.braking]
	for i in values.size():
		var row := p + Vector2(23, 80 + i * 39)
		var delta: float = (values[i] - 1.) * 100.
		ui.label(row, METRICS[i], 16, ui.PAPER)
		bar(ui, row + Vector2(215, -6), delta / 3., 88, accent)
		right(ui, row + Vector2(312, 0), 92, percent(delta), 16, ui.PAPER)


static func compare(ui, p: Vector2, plan: Plan):
	characteristics(ui, p + Vector2(0, 332), plan)
	var origin := p + Vector2(485, 0)
	var field := plan.roster
	var neutral := lap(plan)
	var frames := {}
	var scale := 1
	for spec in field.grid:
		var frame: String = spec.chassis
		if not frames.has(frame):
			var ms := lap(plan, frame)
			frames[frame] = {
				"name": field.teams[frame], "ms": ms, "accent": Color(spec.color).lightened(.17)
			}
			scale = maxi(scale, absi(ms - neutral))
	var order := frames.values()
	order.sort_custom(func(a, b): return a.ms < b.ms if a.ms != b.ms else a.name < b.name)
	var chosen := field.team(plan.number) if plan.number else ""
	ui.box(Rect2(origin, Vector2(691, 555)), PLATE, 14)
	var label: String = Plan.Catalog.entries[field.id].label
	ui.label(origin + Vector2(24, 36), label + "   /   Soft tyres", 22, ui.PAPER, true)
	right(
		ui,
		origin + Vector2(370, 36),
		296,
		"Equal car     " + ui.clock(neutral * .001),
		17,
		ui.GREEN
	)
	ui.label(origin + Vector2(24, 74), "2024 TEAM", 13, ui.MUTED, true)
	ui.caption(
		Rect2(origin + Vector2(236, 54), Vector2(288, 32)), "SECONDS VS. EQUAL CAR", 13, ui.MUTED
	)
	right(ui, origin + Vector2(552, 74), 114, "SOFT LAP", 13, ui.MUTED)
	for i in order.size():
		var row: Dictionary = order[i]
		var pos := origin + Vector2(0, 87 + i * 42)
		var diff := int(row.ms) - neutral
		var tint: Color = ui.MUTED if diff == 0 else (ui.GREEN if diff < 0 else ui.AMBER)
		if row.name == chosen:
			ui.box(Rect2(pos + Vector2(11, 0), Vector2(669, 41)), Color("253349"), 6)
		ui.draw_rect(Rect2(pos + Vector2(24, 10), Vector2(4, 21)), row.accent)
		ui.label(pos + Vector2(43, 27), row.name, 16, ui.PAPER, true)
		bar(ui, pos + Vector2(334, 21), float(diff) / scale, 100, tint)
		var seconds := "%+.3f" % (diff * .001) if diff else "0.000"
		right(ui, pos + Vector2(438, 27), 82, seconds, 16, tint)
		right(ui, pos + Vector2(532, 27), 134, ui.clock(row.ms * .001), 17, ui.PAPER)
	ui.draw_rect(Rect2(origin + Vector2(24, 512), Vector2(643, 1)), RULE)
	ui.label(
		origin + Vector2(24, 539),
		"Simulated laps    ·    Dry track    ·    No traffic    ·    " + controls(plan),
		15,
		ui.MUTED
	)
