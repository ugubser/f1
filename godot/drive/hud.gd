extends "res://panel.gd"
## Shared cockpit and control setup. Race-specific panels live in RaceHUD.
const Controls = preload("res://drive/controls.gd")
const Monza = preload("res://drive/monza.gd")
const RaceHUD = preload("res://drive/race_hud.gd")
const AMBER := Color("ffc860")
const SURFACE := Color("192333")
const RAIL := Color("344156")
const PAPER := Color("f1f5fc")
const DARK := Color("0a101ae8")
var route := PackedVector2Array()
var center := Vector2.ZERO
var scale_map := 1.


func setup(session):
	super.setup(session)
	var bounds := Rect2(session.track.points[0], Vector2.ZERO)
	for p in session.track.points:
		bounds = bounds.expand(p)
	center = bounds.get_center()
	scale_map = 146. / maxf(bounds.size.x, bounds.size.y)
	for i in range(0, session.track.length, 9):
		route.append(map_point(session.track.points[i]))
	route.append(route[0])


func map_point(p: Vector2) -> Vector2:
	return (p - center) * scale_map


func caption(rect: Rect2, text: String, height := 14, color := PAPER):
	draw_string(
		bold,
		rect.position + Vector2(0., rect.size.y * .5 + height * .35),
		text,
		HORIZONTAL_ALIGNMENT_CENTER,
		rect.size.x,
		height,
		color
	)


func clock(seconds: float) -> String:
	var ms := roundi(seconds * 1000.)
	if ms >= 3600000:
		return "%d:%02d:%02d.%03d" % [ms / 3600000, (ms / 60000) % 60, (ms / 1000) % 60, ms % 1000]
	return "%d:%02d.%03d" % [ms / 60000, (ms / 1000) % 60, ms % 1000]


func _draw():
	buttons.clear()
	if view.gp and view.gp.finished:
		RaceHUD.results(self, view.gp)
	elif view.paused:
		setup_screen()
	elif not view.clean:
		driving()
	elif view.car.wrong_way or view.car.outside:
		warning()
	if view.gp and not view.paused:
		RaceHUD.signal_lights(self, view.gp)


func setup_screen():
	draw_rect(Rect2(Vector2.ZERO, size), Color(0, .018, .05, .15))
	if not view.controls.wizard:
		chip("solo", Rect2(42, 30, 148, 40), "Solo practice", view.gp == null)
		chip("gp", Rect2(199, 30, 187, 40), "Italian Grand Prix", view.gp != null)
		if view.gp:
			RaceHUD.event_card(self, view.gp)
	var x := size.x - 486.
	chip("camera", Rect2(x - 264, 30, 114, 40), ("Onboard" if view.onboard else "Chase") + "   C")
	chip(
		"mute", Rect2(x - 140, 30, 130, 40), "Sound off   M" if view.sound.muted else "Sound on   M"
	)
	chip("tour", Rect2(x, 30, 88, 40), "Tour")
	chip("race", Rect2(x + 98, 30, 134, 40), "Race replay")
	var host = view.parent_view
	chip("quality", Rect2(x + 242, 30, 128, 40), host.PROFILES[host.profile] + "    G")
	chip("fullscreen", Rect2(x + 380, 30, 66, 40), "F11")
	var at := Vector2(42., (size.y - 568.) * .5)
	var c: Controls = view.controls
	box(Rect2(at, Vector2(480, 568)), PANEL, 18)
	for i in 3:
		draw_rect(
			Rect2(at + Vector2(28 + i * 15, 26), Vector2(15, 4)),
			[Color("36c492"), Color.WHITE, RED][i]
		)
	label(at + Vector2(85, 33), "DRIVE     /     MONZA     /     2024", 13, MUTED, true)
	draw_string(
		font,
		at + Vector2(340, 33),
		"v" + str(ProjectSettings.get_setting("application/config/version")),
		HORIZONTAL_ALIGNMENT_RIGHT,
		112,
		13,
		MUTED
	)
	var title := "Ferrari SF-24"
	if view.started:
		title = "Race paused" if view.gp else "Practice paused"
		if view.car.stopped:
			title = "Off track"
	label(at + Vector2(26, 78), title, 32, PAPER, true)
	if view.started:
		label(at + Vector2(346, 73), clock(view.car.lap.elapsed), 19, MUTED, true)
	else:
		label(at + Vector2(398, 78), "16", 32, RED, true)
	var select := Rect2(at + Vector2(28, 100), Vector2(424, 43))
	box(select, SURFACE, 7)
	var can_select := not c.disconnected and not Input.get_connected_joypads().is_empty()
	var device := "Disconnected" if c.disconnected else c.name
	draw_string(bold, at + Vector2(42, 127), device, HORIZONTAL_ALIGNMENT_LEFT, 312, 16, PAPER)
	if can_select and not c.wizard:
		button("device", select)
		label(at + Vector2(364, 126), "Switch   ›", 14, GREEN, true)
	elif c.keyboard:
		label(at + Vector2(284, 126), "No joystick detected", 14, MUTED)
	if c.disconnected:
		label(at + Vector2(28, 203), "Controller disconnected", 20, AMBER, true)
		label(at + Vector2(28, 241), "Reconnect your stick or switch to the keyboard.")
		label(at + Vector2(28, 273), "The car will wait until you resume.", 15, MUTED)
		chip("device", Rect2(at + Vector2(28, 470), Vector2(424, 54)), "Use keyboard", true)
	elif c.wizard:
		calibration(at, c)
	else:
		if c.keyboard:
			keyboard(at, c)
		else:
			controller(at, c)
		primary(at, c)
	var keys := "C   Camera         R   Recover         Space   Pause         Esc   Tour"
	if c.wizard:
		keys = "Esc   Cancel calibration and keep the previous controls"
	label(at + Vector2(28, 549), keys, 13, MUTED)


func keyboard(at: Vector2, c: Controls):
	var bindings := [["W", "Accelerate"], ["S", "Brake"], ["A", "Steer left"], ["D", "Steer right"]]
	for i in bindings.size():
		var pos := at + Vector2(28 + (i % 2) * 216, 174 + (i / 2) * 56)
		var key := Rect2(pos, Vector2(41, 37))
		box(key, RAIL, 8)
		caption(key, bindings[i][0], 17)
		label(pos + Vector2(54, 24), bindings[i][1], 16, PAPER, true)
	label(at + Vector2(28, 304), "You can also drive with the arrow keys.", 15, MUTED)
	if OS.get_name() == "macOS" and Input.get_connected_joypads().is_empty():
		label(at + Vector2(28, 332), "For a flight stick, open Drive Monza.command.", 15, MUTED)
	else:
		label(
			at + Vector2(28, 332), "Follow the corner prompts and brake before turn-in.", 15, MUTED
		)
	label(at + Vector2(28, 396), "Brake response", 16, PAPER, true)
	chip(
		"pressure",
		Rect2(at + Vector2(291, 368), Vector2(161, 43)),
		"%d ms   ›" % roundi(Controls.PRESSURES[c.pressure] * 1000)
	)


func controller(at: Vector2, c: Controls):
	var lever := c.mode == "lever"
	chip("lever", Rect2(at + Vector2(28, 154), Vector2(142, 38)), "Throttle lever", lever)
	chip("stick", Rect2(at + Vector2(178, 154), Vector2(142, 38)), "Push forward", not lever)
	chip("calibrate", Rect2(at + Vector2(328, 154), Vector2(124, 38)), "Calibrate")
	var hint := (
		"Set the lever to idle and centre the grip."
		if lever
		else "Centre the stick and release all buttons."
	)
	if c.binding:
		hint = (
			"Twist  A%d      Throttle  A%d      Brake  B%d"
			% [c.binding.steering, c.binding.throttle, c.binding.brake]
		)
	label(at + Vector2(28, 220), hint, 15, PAPER, true)
	axes(at + Vector2(28, 238), c)
	pedals(at + Vector2(28, 303), c.value, 424)
	label(at + Vector2(28, 354), c.notice, 14, GREEN)
	chip(
		"dead",
		Rect2(at + Vector2(28, 372), Vector2(137, 39)),
		"Dead zone  %d%%" % roundi(Controls.DEAD_ZONES[c.dead] * 100)
	)
	chip(
		"response",
		Rect2(at + Vector2(173, 372), Vector2(120, 39)),
		"Steer  " + Controls.FEELS[c.response]
	)
	chip(
		"pressure",
		Rect2(at + Vector2(301, 372), Vector2(151, 39)),
		"Brake  %d ms" % roundi(Controls.PRESSURES[c.pressure] * 1000)
	)


func primary(at: Vector2, c: Controls):
	var action := "pause"
	var title := "Resume" if view.started else "Start driving"
	var note: String = view.reason
	var tint := MUTED
	var disabled := false
	if view.gp and not view.started:
		title = "Start race"
	if not c.ready():
		action = "calibrate"
		title = "Calibrate controls"
		note = (
			Controls.Bindings.LEVER_HINT
			if c.mode == "lever"
			else "Move one control at a time when prompted."
		)
	elif view.gp and not view.gp.ready:
		if view.gp.feed.error:
			note = view.gp.feed.error
			title = "Retry recording"
			action = "retry"
			tint = AMBER
		else:
			note = view.gp.feed.status
			title = "Waiting for the field"
			disabled = true
	elif not c.neutral():
		note = "Centre steering, release the brake and return to idle."
		if c.reversing:
			note = "Move the lever out of reverse to the idle stop."
		elif (
			c.binding
			and c.binding.uses_copilot_stops()
			and is_zero_approx(c.axes[c.binding.throttle])
		):
			note = Controls.Bindings.LEVER_HINT
		tint = AMBER
		disabled = true
	elif view.car.stopped:
		title = "Recover on track"
		action = "reset"
		note = "This lap is invalid. Recover to retry the corner."
		tint = AMBER
	elif note.is_empty() and view.gp:
		note = (
			"Accelerate when the five red lights go out."
			if not view.started
			else "Race clock paused."
		)
	elif note.is_empty():
		note = "Dry track   ·   Automatic gears   ·   Offline practice"
	draw_string(font, at + Vector2(28, 448), note, HORIZONTAL_ALIGNMENT_LEFT, 424., 14, tint)
	var rect := Rect2(at + Vector2(28, 470), Vector2(424, 54))
	if view.started and c.ready() and not view.gp:
		rect.size.x = 268
		chip("restart", Rect2(at + Vector2(306, 470), Vector2(146, 54)), "New run")
	if disabled:
		box(rect, SURFACE, 8)
		caption(rect, title, 17, MUTED)
	else:
		box(rect, Color("d6263e"), 8)
		button(action, rect)
		caption(rect, title + "    ›", 18)


func axes(at: Vector2, c: Controls):
	for i in c.axes.size():
		var x := at + Vector2(i * 43., 0.)
		var v := c.axes[i]
		var bar := Color("697990") if absf(v) < .06 else GREEN
		label(x, "A%d" % i, 12, MUTED)
		draw_rect(Rect2(x + Vector2(0, 8), Vector2(37, 4)), RAIL)
		draw_rect(Rect2(x + Vector2(18 + minf(v * 18., 0.), 8), Vector2(absf(v) * 18., 4)), bar)
		draw_rect(Rect2(x + Vector2(18, 6), Vector2(1, 8)), MUTED)
		label(x + Vector2(0, 30), "%+.2f" % v, 12, MUTED)


func calibration(at: Vector2, c: Controls):
	var w = c.wizard
	for i in 5:
		draw_rect(
			Rect2(at + Vector2(28 + i * 86, 175), Vector2(80, 4)),
			GREEN if i < w.step else (RED if i == w.step else RAIL)
		)
	label(at + Vector2(28, 217), "CALIBRATION     /     %d OF 5" % (1 + w.step), 14, MUTED, true)
	label(at + Vector2(28, 259), w.prompt(), 18, PAPER, true)
	label(at + Vector2(28, 295), w.message, 15, GREEN)
	axes(at + Vector2(28, 345), c)
	label(
		at + Vector2(28, 423),
		"Buttons     " + ("—" if c.buttons.is_empty() else str(c.buttons)),
		15,
		MUTED
	)
	chip("cancel", Rect2(at + Vector2(28, 470), Vector2(200, 51)), "Cancel")
	chip("calibrate", Rect2(at + Vector2(238, 470), Vector2(214, 51)), "Start over")


func pedals(at: Vector2, input: Vector3, width: float):
	var span := (width - 28.) / 3.
	for i in 3:
		var pos := at + Vector2(i * (span + 14.), 0)
		label(pos, ["STEER", "THROTTLE", "BRAKE"][i], 12, MUTED, true)
		var v := input[i]
		var offset := span * .5 if i == 0 else 0.
		var amount := v * (span - offset)
		draw_rect(Rect2(pos + Vector2(0., 9.), Vector2(span, 6.)), RAIL)
		draw_rect(
			Rect2(pos + Vector2(offset + minf(0., amount), 9.), Vector2(absf(amount), 6.)),
			[PAPER, GREEN, RED][i]
		)
		if i == 0:
			draw_rect(Rect2(pos + Vector2(offset - 1., 7.), Vector2(2., 10.)), PAPER)


func driving():
	var car = view.car
	var mid := size.x * .5
	if view.gp:
		RaceHUD.tower(self, view.gp)
	else:
		practice_time()
	chip(
		"camera",
		Rect2(size.x - 290, 26, 128, 40),
		("Onboard" if view.onboard else "Chase") + "   C"
	)
	chip("pause", Rect2(size.x - 152, 26, 124, 40), "Pause   Esc")
	if car.wrong_way or car.outside:
		warning()
	elif not view.gp or (not view.gp.waiting() and car.running_time >= 1.):
		corner(Vector2(mid - 132., 26))
	minimap(Vector2(116, size.y - 122.))
	instruments(Vector2(size.x - 364., size.y - 194.))


func practice_time():
	var car = view.car
	var lap = car.lap
	var top := Vector2(28, 26)
	box(Rect2(top, Vector2(244, 84)), DARK)
	var status := "LAP %02d    /    S%d" % [lap.number, lap.sector]
	if not lap.number:
		status = "TIMING LINE    /    %d m" % ceili(view.track.length - car.station)
	if lap.number and not lap.valid:
		status = "LAP %02d    /    INVALID" % lap.number
	label(top + Vector2(19, 26), status, 14, AMBER if lap.number and not lap.valid else MUTED, true)
	label(top + Vector2(18, 65), clock(lap.elapsed), 31, PAPER, true)
	if lap.last_time > 0.:
		box(Rect2(top + Vector2(0, 91), Vector2(244, 39)), DARK, 9)
		label(
			top + Vector2(19, 117),
			("LAST     " + clock(lap.last_time)) if lap.last_valid else "PREVIOUS LAP INVALID",
			15,
			GREEN if lap.last_valid else AMBER,
			true
		)


func warning():
	var rect := Rect2(size.x * .5 - 156., 28., 312., 54.)
	box(rect, Color("ad2037"))
	caption(
		rect, ("Wrong way" if view.car.wrong_way else "Off track") + "     /     R to recover", 16
	)


func corner(at: Vector2):
	var car = view.car
	var turn: Array = view.track.next_turn(car.station)
	var distance: float = turn[0] - car.station
	if distance < -8.:
		distance += view.track.length
	var stopping: float = car.braking_distance(turn[3])
	var braking := stopping > maxf(0., distance)
	var prepare: bool = stopping > 0. and (distance - stopping) < car.speed * .8
	var color := RED if braking else (AMBER if prepare else GREEN)
	box(Rect2(at, Vector2(264, 74)), DARK)
	var tile := Color("d6263e") if braking else (Color("93560d") if prepare else SURFACE)
	box(Rect2(at + Vector2(10, 10), Vector2(54, 54)), tile, 8)
	var s: float = turn[1]
	var p := at + Vector2(37, 37)
	draw_polyline(
		[p + Vector2(-10 * s, 16), p + Vector2(-10 * s, -6), p + Vector2(13 * s, -6)],
		PAPER,
		4,
		true
	)
	draw_polyline(
		[p + Vector2(4 * s, -15), p + Vector2(13 * s, -6), p + Vector2(4 * s, 3)], PAPER, 4, true
	)
	label(at + Vector2(78, 30), turn[2], 17, PAPER, true)
	var cue := "BRAKE" if braking else "%d m" % (roundi(maxf(0., distance) / 5.) * 5)
	label(at + Vector2(78, 55), cue, 15, color, true)
	label(at + Vector2(157, 55), "%d km/h" % turn[3], 15, MUTED)


func minimap(at: Vector2):
	box(Rect2(at - Vector2(88, 94), Vector2(176, 188)), DARK, 15)
	draw_set_transform(at)
	draw_polyline(route, RAIL, 7., true)
	draw_polyline(route, PAPER, 2.5, true)
	var turn: Array = view.track.next_turn(view.car.station)
	draw_circle(map_point(view.track.points[turn[0]]), 4., AMBER, true, -1, true)
	if view.gp:
		for n in view.gp.opponents.dots:
			var point := map_point(view.gp.opponents.dots[n])
			draw_circle(point, 4.2, DARK, true, -1, true)
			var team: Color = RaceHUD.REF if n == 16 else view.gp.board.field[n].color
			draw_circle(point, 3.1, team, true, -1, true)
	var dot := map_point(view.car.position)
	draw_circle(dot, 8., DARK, true, -1, true)
	draw_circle(dot, 6., RED, true, -1, true)
	draw_circle(dot, 2.5, Color.WHITE, true, -1, true)
	draw_set_transform(Vector2.ZERO)


func instruments(at: Vector2):
	var car = view.car
	box(Rect2(at, Vector2(336, 166)), DARK)
	for i in 14:
		var color: Color = GREEN if i < 7 else (AMBER if i < 11 else RED)
		var lit: bool = car.rpm > 6300. + i * 420.
		box(Rect2(at + Vector2(20 + i * 21.4, 17), Vector2(17., 6.)), color if lit else RAIL, 2)
	var gear := Rect2(at + Vector2(20, 37), Vector2(66, 66))
	box(gear, Color("cc233d"), 10)
	caption(gear, str(car.gear), 44)
	draw_string(
		bold,
		at + Vector2(92, 93),
		str(roundi(car.speed * 3.6)),
		HORIZONTAL_ALIGNMENT_RIGHT,
		134,
		57,
		PAPER
	)
	label(at + Vector2(242, 91), "KM/H", 18, MUTED, true)
	pedals(at + Vector2(20, 130), Vector3(car.steer, car.throttle, car.brake), 296.)
