extends RefCounted
## A lap-based forecast, shared by the pit sheet and timing tower.
## The cursor follows the leader. Water is what the driver's tyres touch.
const Event = preload("res://drive/racing/event.gd")
const Weather = preload("res://drive/racing/weather.gd")
const Stint = preload("res://drive/racing/stint.gd")
const Strategy = preload("res://drive/racing/strategy_hud.gd")
const WATER := Color("83cdfc")
const MIST := Color("c5d8e3")


static func icon(ui, at: Vector2, sky: Weather):
	if sky.mode == Weather.Mode.FOG and sky.fog > .06:
		for i in 3:
			var start := at + Vector2(-11 + (i % 2) * 4, -6 + 6 * i)
			ui.draw_line(start, start + Vector2(19, 0), MIST, 2., true)
		return
	if sky.cloud < .85:
		var p := at + Vector2(5, -5) if sky.cloud > .16 else at
		if ui.view.parent_view.venue.night:
			ui.draw_arc(p, 7., .1, 1.45 * PI, 20, MIST, 4., true)
			ui.draw_circle(p + Vector2(6, -6), 1.5, WATER, true, -1., true)
		else:
			ui.draw_circle(p, 6., ui.AMBER, true, -1., true)
			for i in 8:
				var d := Vector2.from_angle(i * TAU / 8.)
				ui.draw_line(p + d * 8., p + d * 11., ui.AMBER, 1.6, true)
	if sky.cloud > .16 or sky.rain > .015:
		for q in [Vector3(-7, 0, 5), Vector3(-1, -3, 7), Vector3(6, -1, 6)]:
			ui.draw_circle(at + Vector2(q.x, q.y), q.z, MIST, true, -1., true)
		ui.draw_rect(Rect2(at + Vector2(-7, 0), Vector2(13, 5)), MIST)
		if sky.rain > .015:
			for i in 3 if sky.rain > .60 else 2:
				var p := at + Vector2(-5 + 7 * i, 7)
				ui.draw_line(p, p + Vector2(-2, 4), WATER, 2., true)


static func forecast(ui, at: Vector2, width: float, sky: Weather):
	var haze := sky.mode == Weather.Mode.FOG
	var bars := floori(width / 5.)
	var step := width / bars
	var time := sky.progress
	for i in bars:
		var p := (i + .5) / bars
		var amount := sky.mist(p) if haze else sky.forecast(p)
		var color := MIST if haze else WATER.lerp(Color("4589fb"), amount)
		if amount < .015:
			color = ui.RAIL
		if p < time:
			color = color.lerp(ui.RAIL, .65)
		var h := 3. + amount * 27.
		ui.draw_rect(Rect2(at + Vector2(i * step, 30. - h), Vector2(step - 1., h)), color)
	var pos := at + Vector2(time * width, -1)
	ui.draw_line(pos, pos + Vector2(0, 34), ui.PAPER, 2.)
	ui.draw_circle(pos, 3., ui.PAPER, true, -1., true)
	ui.label(at + Vector2(0, 47), "L1" if sky.laps > 1 else "Start", 12, ui.MUTED)
	ui.caption(Rect2(at + Vector2(0, 33), Vector2(width, 20)), "FOG" if haze else "RAIN", 11, MIST)
	var end := "L%d" % sky.laps if sky.laps > 1 else "Finish"
	ui.draw_string(
		ui.bold, at + Vector2(0, 47), end, HORIZONTAL_ALIGNMENT_RIGHT, width, 12, ui.MUTED
	)


static func advice_chip(ui, rect: Rect2, event: Event):
	var sim := event.sim
	var pit := sim.pit
	var sky := sim.weather
	var choice := sim.advice()
	var text := "Stay on " + Stint.label(sim.player.compound).capitalize()
	var color: Color = ui.MUTED
	var button := false
	if sim.control.storm_hold:
		text = "Waiting for visibility"
	elif pit.locked:
		text = "Pit lane    ·    " + Stint.label(pit.next_tyre).capitalize()
	elif choice and (pit.requested != pit.available_lap() or pit.next_tyre != choice):
		var key := Strategy.hotkey(ui, "advice_button", "B")
		text = (
			"%s    Box L%d   ·   %s" % [key, pit.available_lap(), Stint.label(choice).capitalize()]
		)
		color = ui.GREEN
		button = true
	elif pit.requested:
		text = "L%d   ·   %s booked" % [pit.requested, Stint.label(pit.next_tyre).capitalize()]
		color = ui.GREEN
	elif sky.mode == Weather.Mode.FOG:
		text = "Low visibility" if sky.fog > .32 else "Visibility improving"
	elif sim.player.stint.aquaplaning > .22:
		text = "Aquaplaning   ·   Lift"
		color = ui.AMBER
	elif sky.rain > .05 and sky.rain_at(sim.car.station) == 0.:
		text = "Dry tunnel    ·    Wet exit"
		color = WATER
	elif sky.rain < .05 and sky.outlook(.8) >= .25:
		text = "Rain in under a lap"
		color = WATER
	elif sky.rain > .3 and sky.outlook(.8) < .05:
		text = "Rain easing this lap"
		color = WATER
	ui.box(rect, Color("16473e") if button else ui.SURFACE, 7)
	ui.caption(rect, text, 14, color)
	if button:
		ui.button("advice", rect)


static func running(ui, event: Event):
	var sim := event.sim
	var sky := sim.weather
	var at := Vector2(28, 344)
	ui.box(Rect2(at, Vector2(244, 148)), ui.DARK, 12)
	icon(ui, at + Vector2(27, 25), sky)
	ui.label(at + Vector2(50, 31), sky.status(), 16, ui.PAPER, true)
	var water := "Dry road"
	if sky.wet:
		water = "Water %d%%" % roundi(sim.player.stint.water * 100.)
	var risk := sim.player.stint.aquaplaning > .22
	ui.draw_string(
		ui.bold,
		at + Vector2(135, 30),
		water,
		HORIZONTAL_ALIGNMENT_RIGHT,
		94,
		13,
		ui.AMBER if risk else WATER
	)
	forecast(ui, at + Vector2(16, 45), 212., sky)
	advice_chip(ui, Rect2(at + Vector2(12, 103), Vector2(220, 34)), event)


static func paused(ui, at: Vector2, event: Event):
	var sky := event.sim.weather
	ui.draw_rect(Rect2(at, Vector2(616, 1)), ui.RAIL)
	icon(ui, at + Vector2(14, 29), sky)
	ui.label(at + Vector2(36, 35), sky.status(), 16, ui.PAPER, true)
	var water := roundi(event.sim.player.stint.water * 100.)
	ui.label(at + Vector2(1, 61), "Water %d%%" % water if sky.wet else "Dry road", 14, WATER)
	forecast(ui, at + Vector2(152, 20), 222., sky)
	ui.label(at + Vector2(405, 26), "RACE ENGINEER", 12, ui.MUTED, true)
	advice_chip(ui, Rect2(at + Vector2(395, 36), Vector2(221, 35)), event)
