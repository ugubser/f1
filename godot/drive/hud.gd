extends "res://panel.gd"
## Shared cockpit and control setup. Race-specific panels live in RaceHUD.
const Controls = preload("res://drive/controls.gd")
const Track = preload("res://drive/track.gd")
const StartHUD = preload("res://drive/start_hud.gd")
const WeekendHUD = preload("res://drive/weekend/hud.gd")
const RunHUD = preload("res://drive/weekend/run_hud.gd")
const CampaignHUD = preload("res://drive/campaign/hud.gd")
const RaceHUD = preload("res://drive/race_hud.gd")
const GameHUD = preload("res://drive/racing/hud.gd")
const TrialHUD = preload("res://drive/trial_hud.gd")
const PracticeHUD = preload("res://drive/practice_hud.gd")
const Aids = preload("res://drive/aids_hud.gd")
const BrakeCue = preload("res://drive/brake_cue.gd")
const ViewsHUD = preload("res://drive/views_hud.gd")
const WheelHUD = preload("res://drive/wheel_hud.gd")
const AMBER := Color("ffc860")
const SURFACE := Color("192333")
const RAIL := Color("344156")
const PAPER := Color("f1f5fc")
const DARK := Color("0a101ae8")
var route := PackedVector2Array()
var segments: Array[PackedVector2Array] = []
var center := Vector2.ZERO
var scale_map := 1.
const CircuitTabs = preload("res://drive/circuit_tabs.gd")
var tabs: CircuitTabs


func setup(session):
	super.setup(session)
	tabs = CircuitTabs.new(session.Catalog.entries, bold, session.track.id)
	var bounds := Rect2(session.track.points[0], Vector2.ZERO)
	for p in session.track.points:
		bounds = bounds.expand(p)
	center = bounds.get_center()
	scale_map = 146. / maxf(bounds.size.x, bounds.size.y)
	for i in range(0, session.track.length, 9):
		route.append(map_point(session.track.points[i]))
	route.append(route[0])
	for section in session.track.sections:
		var path := PackedVector2Array()
		for i in range(section.start, section.finish, 6):
			path.append(map_point(session.track.points[i]))
		path.append(map_point(session.track.points[section.finish]))
		segments.append(path)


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
	if view.force_tests and view.force_tests.opened:
		view.force_tests.draw(self)
		return
	if view.dash_menu.opened:
		view.dash_menu.draw(self)
		return
	if view.wheel_buttons.opened:
		WheelHUD.buttons(self, view.wheel_buttons)
		return
	if view.views.editing:
		ViewsHUD.editor(self, view.views)
		return
	if view.menu.opened:
		if view.menu.page == "weekend":
			WeekendHUD.draw_weekend(self, view.menu)
		elif view.menu.page == "campaign":
			CampaignHUD.draw_campaign(self, view.menu)
		else:
			StartHUD.draw(self, view.menu)
		return
	if view.choosing:
		PracticeHUD.picker(self, view.trial)
	elif view.timing and view.timing.finished:
		RunHUD.results(self, view.timing)
	elif view.practice and view.practice.finished:
		PracticeHUD.results(self, view.practice)
	elif view.gp and view.gp.finished:
		RaceHUD.results(self, view.gp)
	elif view.interactive and view.interactive.finished:
		GameHUD.results(self, view.interactive)
	elif view.trial and view.trial.finished:
		TrialHUD.results(self, view.trial)
	elif view.paused:
		setup_screen()
	elif not view.clean:
		driving()
	elif view.car.wrong_way or view.car.outside:
		warning()
	if view.event_race and not view.paused and not view.event_race.finished:
		RaceHUD.signal_lights(self, view.event_race)
		if view.clean:
			var tag := Rect2(28., 26., 228., 34.)
			box(tag, DARK, 9)
			caption(
				tag,
				(
					"Campaign   ·   Contact on"
					if view.championship
					else (
						"Single Race   ·   Contact on"
						if view.interactive
						else "Recorded   ·   No contact"
					)
				),
				14
			)
		if view.interactive:
			GameHUD.proximity(self, view.interactive)
	if view.trial and not view.paused:
		TrialHUD.start(self, view.trial)
	if view.timing and not view.paused and view.timing.countdown > 0.:
		TrialHUD.countdown(self, view.timing.countdown, view.track.rolling_kmh)
	if view.practice and not view.paused and view.practice.countdown > 0.:
		TrialHUD.countdown(self, view.practice.countdown, view.practice.section.kmh)


func setup_screen():
	draw_rect(Rect2(Vector2.ZERO, size), Color(0, .018, .05, .15))
	if not view.controls.wizard:
		chip("start", Rect2(42, 30, 80, 40), "Start  F3")
		if view.weekend:
			chip("weekend", Rect2(129, 30, 209, 40), "Race weekend    Esc", true)
			box(Rect2(347, 30, 175, 40), DARK, 7)
			caption(Rect2(347, 30, 175, 40), view.weekend.title(view.weekend.stage), 14, PAPER)
		elif view.championship:
			chip("campaign", Rect2(129, 30, 209, 40), "Season overview    Esc", true)
			var title := (
				"Round %d of %d" % [view.round_index + 1, view.championship.calendar.events.size()]
			)
			box(Rect2(347, 30, 175, 40), DARK, 7)
			caption(Rect2(347, 30, 175, 40), title, 15, PAPER)
		else:
			chip(
				"solo",
				Rect2(129, 30, 77, 40),
				"Full lap" if view.practice else "Practice",
				not view.event_race and not view.trial and not view.practice
			)
			chip("trial", Rect2(213, 30, 78, 40), "Trial", view.trial != null)
			chip("gp", Rect2(298, 30, 109, 40), "Recorded GP", view.gp != null)
			chip("single_race", Rect2(414, 30, 108, 40), "Single Race", view.interactive != null)
		Aids.settings(self)
		if view.gp:
			RaceHUD.event_card(self, view.gp)
		elif view.interactive:
			GameHUD.setup(self, view.interactive)
		elif view.timing:
			RunHUD.setup(self, view.timing)
		elif view.trial:
			TrialHUD.setup(self, view.trial)
		else:
			Aids.lesson(self)
	var x := size.x - 486.
	chip("camera", Rect2(x - 264, 30, 114, 40), view.views.rig.title() + "   C")
	chip(
		"mute", Rect2(x - 140, 30, 130, 40), "Sound off   M" if view.sound.muted else "Sound on   M"
	)
	if view.championship or view.weekend:
		if not view.controls.wizard:
			box(Rect2(x, 30, 232, 40), DARK, 7)
			caption(
				Rect2(x, 30, 232, 40),
				(
					"Season slot %d    ·    2024" % (view.championship.slot + 1)
					if view.championship
					else "Single Race   ·   2024"
				),
				14,
				PAPER
			)
	else:
		chip("tour", Rect2(x, 30, 88, 40), "Tour")
		chip("race", Rect2(x + 98, 30, 134, 40), "Race replay")
	var host = view.parent_view
	chip("quality", Rect2(x + 242, 30, 128, 40), host.PROFILES[host.profile] + "    G")
	chip("fullscreen", Rect2(x + 380, 30, 66, 40), "F11")
	var at := Vector2(42., (size.y - 568.) * .5)
	var c: Controls = view.controls
	if view.started and view.history.cause and not c.wizard:
		var cause := Rect2(at.x, at.y - 38, 480, 30)
		box(cause, DARK, 8)
		caption(cause, "Paused    ·    " + view.history.cause, 14, AMBER)
	box(Rect2(at, Vector2(480, 568)), PANEL, 18)
	if c.wizard or view.championship or view.weekend:
		label(at + Vector2(26, 33), str(view.track.roster.year), 13, MUTED, true)
		label(at + Vector2(108, 33), view.track.title, 13, PAPER, true)
	else:
		tabs.draw(self, at, view.track.id, view.pending_circuit)
	draw_string(
		font,
		at + Vector2(353, 33),
		"v" + str(ProjectSettings.get_setting("application/config/version")),
		HORIZONTAL_ALIGNMENT_RIGHT,
		112,
		13,
		MUTED
	)
	var roster: Track.Roster = view.track.roster
	var title := roster.driver_name(view.number)
	if view.started:
		title = "Race paused" if view.event_race else "Practice paused"
		if view.timing:
			title = view.timing.stage + " paused"
		if view.trial:
			title = "Trial paused"
		if view.car.stopped:
			title = "Barrier impact" if view.car.crashed else "Off track"
			if view.interactive and view.interactive.sim.contact.crash:
				title = "Car contact"
	var title_size := (
		30 if bold.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x < 332. else 26
	)
	label(at + Vector2(26, 78), title, title_size, PAPER, true)
	if view.started:
		var elapsed: float = view.car.running_time if view.practice else view.car.lap.elapsed
		label(at + Vector2(346, 73), clock(elapsed), 19, MUTED, true)
	else:
		var color := Color(roster.drivers[view.number].color)
		draw_string(
			bold,
			at + Vector2(366, 78),
			"#%d" % view.number,
			HORIZONTAL_ALIGNMENT_RIGHT,
			83,
			30,
			color
		)
		if (
			(view.interactive or view.warmup)
			and not c.wizard
			and not view.championship
			and not view.weekend
		):
			button("edit_driver", Rect2(at + Vector2(21, 44), Vector2(437, 49)))
	var select := Rect2(at + Vector2(28, 100), Vector2(424, 43))
	box(select, SURFACE, 7)
	var connecting: bool = view.dashboard.base.pending
	var can_select := (
		not connecting and not c.disconnected and not Input.get_connected_joypads().is_empty()
	)
	var device := "Disconnected" if c.disconnected else c.name
	if connecting:
		device = "Thrustmaster TS-XW"
	draw_string(bold, at + Vector2(42, 127), device, HORIZONTAL_ALIGNMENT_LEFT, 312, 16, PAPER)
	if can_select and not c.wizard:
		button("device", select)
		label(at + Vector2(364, 126), "Switch   ›", 14, GREEN, true)
	elif connecting:
		label(at + Vector2(339, 126), "Connecting…", 14, MUTED)
	elif c.keyboard:
		label(at + Vector2(284, 126), "No controller detected", 14, MUTED)
	if connecting or view.dashboard.recoverable(c):
		wheel_startup(at)
	elif c.disconnected:
		label(at + Vector2(28, 203), "Controller disconnected", 20, AMBER, true)
		label(at + Vector2(28, 241), "Reconnect your controller or use the keyboard.")
		label(at + Vector2(28, 273), "The car will wait until you resume.", 15, MUTED)
		chip("device", Rect2(at + Vector2(28, 470), Vector2(424, 54)), "Use keyboard", true)
	elif c.wizard and c.wheel:
		WheelHUD.calibration(self, at, c)
	elif c.wizard:
		calibration(at, c)
	else:
		if c.keyboard:
			keyboard(at, c)
		else:
			controller(at, c)
		primary(at, c)
	if not c.wizard and view.car.stopped:
		# A stop is exactly when the driver may need diagnostics.
		view.dash_menu.indicator(self, Rect2(at + Vector2(0, 586), Vector2(160, 38)))
	elif not c.wizard:
		var row := at + Vector2(0, 586)
		box(Rect2(row, Vector2(480, 54)), PANEL, 11)
		chip("views", Rect2(row + Vector2(8, 8), Vector2(84, 38)), "Views   V")
		var mode: String = view.views.MODES[view.views.rig.mirrors]
		chip("mirrors", Rect2(row + Vector2(100, 8), Vector2(118, 38)), "Mirror  " + mode + "   I")
		chip(
			"gearbox",
			Rect2(row + Vector2(226, 8), Vector2(134, 38)),
			"Gears  " + Controls.Gearbox.SHORT[c.transmission]
		)
		view.dash_menu.indicator(self, Rect2(row + Vector2(368, 8), Vector2(104, 38)))
	var keys := "C   Camera         R   Recover         Space   Pause         Esc   Tour"
	if view.trial:
		keys = "C  Camera      L  Ghost      R  Restart      Space  Pause      Esc  Tour"
	if view.practice:
		keys = "C   Camera      P   Corners      R   Retry      Space   Pause      Esc   Tour"
	if view.championship:
		keys = "C   Camera       R   Recover       Space   Pause       Esc   Season"
	if view.weekend:
		keys = "C   Camera     R   Recover     Space   Pause     Esc   Weekend"
		if view.timing:
			keys = "C   Camera     R   End run     Space   Pause     Esc   Weekend"
	if c.wizard:
		keys = "Esc   Cancel calibration and keep the previous controls"
	if view.pending_circuit:
		keys = "Select End run? again to switch circuits, or resume to keep driving."
	label(at + Vector2(28, 549), keys, 13, AMBER if view.pending_circuit else MUTED)


func wheel_startup(at: Vector2):
	var dash = view.dashboard
	if dash.base.pending:
		var message := "Starting the TS-XW" if dash.base.starting else "Checking wheel mode"
		label(at + Vector2(28, 205), message, 22, PAPER, true)
		label(at + Vector2(28, 244), "Keep clear while the wheel calibrates.", 16, AMBER)
		label(at + Vector2(28, 278), "Drive will reconnect the pedals and display.", 15, MUTED)
		return
	var message: String = (
		dash.base_error if dash.base_error else "The TS-XW is disconnected or in startup mode."
	)
	label(at + Vector2(28, 205), "Reconnect the wheel", 22, PAPER, true)
	label(at + Vector2(28, 244), message, 15, AMBER)
	label(at + Vector2(28, 278), "Keep clear while the wheel calibrates.", 15, MUTED)
	chip("pause", Rect2(at + Vector2(28, 470), Vector2(250, 54)), "Reconnect   ·   Return", true)
	chip("keyboard", Rect2(at + Vector2(289, 470), Vector2(163, 54)), "Use keyboard")


func keyboard(at: Vector2, c: Controls):
	var bindings := [["W", "Accelerate"], ["S", "Brake"], ["A", "Steer left"], ["D", "Steer right"]]
	for i in bindings.size():
		var pos := at + Vector2(28 + (i % 2) * 216, 174 + (i / 2) * 56)
		var key := Rect2(pos, Vector2(41, 37))
		box(key, RAIL, 8)
		caption(key, bindings[i][0], 17)
		label(pos + Vector2(54, 24), bindings[i][1], 16, PAPER, true)
	if c.waiting_for_wheel:
		label(
			at + Vector2(28, 304), "Waiting for the TS-XW. Check Wheel.command can help.", 14, AMBER
		)
		label(
			at + Vector2(28, 332),
			"If listed under another name, switch to it and pick Wheel.",
			14,
			MUTED
		)
	else:
		label(at + Vector2(28, 304), "You can also drive with the arrow keys.", 15, MUTED)
		var hint := "Follow the corner prompts and brake before turn-in."
		if OS.get_name() == "macOS" and Input.get_connected_joypads().is_empty():
			hint = "For a wheel or flight stick, use the Drive launcher."
		if c.transmission:
			hint = "Z   Downshift         X   Upshift         Q   Look behind"
		label(at + Vector2(28, 332), hint, 15, MUTED)
	label(at + Vector2(28, 396), "Brake response", 16, PAPER, true)
	chip(
		"pressure",
		Rect2(at + Vector2(291, 368), Vector2(161, 43)),
		"%d ms   ›" % roundi(Controls.PRESSURES[c.pressure] * 1000)
	)


func controller(at: Vector2, c: Controls):
	chip(
		"twist",
		Rect2(at + Vector2(28, 152), Vector2(102, 35)),
		"Twist",
		not c.wheel and not c.sideways
	)
	chip(
		"side",
		Rect2(at + Vector2(138, 152), Vector2(136, 35)),
		"Side to side",
		not c.wheel and c.sideways
	)
	chip("wheel", Rect2(at + Vector2(282, 152), Vector2(170, 35)), "Wheel + pedals", c.wheel)
	if c.wheel:
		WheelHUD.inputs(self, at, c)
		if not c.binding:
			return
	else:
		stick(at, c)
	chip(
		"dead",
		Rect2(at + Vector2(28, 372), Vector2(137, 39)),
		"Dead zone  %d%%" % roundi(c.dead_zones[c.dead] * 100)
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


func stick(at: Vector2, c: Controls):
	var lever := c.mode == "lever"
	var width := 144 if c.binding else 208
	chip("lever", Rect2(at + Vector2(28, 194), Vector2(width, 35)), "Throttle lever", lever)
	chip(
		"stick", Rect2(at + Vector2(36 + width, 194), Vector2(width, 35)), "Push forward", not lever
	)
	if c.binding:
		chip("calibrate", Rect2(at + Vector2(332, 194), Vector2(120, 35)), "Calibrate")
	var hint := (
		"Set the lever to idle and centre the grip."
		if lever
		else "Centre the stick and release all buttons."
	)
	if c.binding:
		hint = (
			"Steer  A%d      Throttle  A%d      Brake  B%d"
			% [c.binding.steering, c.binding.throttle, c.binding.brake]
		)
	label(at + Vector2(28, 251), hint, 15, PAPER, true)
	axes(at + Vector2(28, 267), c)
	pedals(at + Vector2(28, 321), c.value, 424)
	label(at + Vector2(28, 359), c.notice, 14, GREEN)


func primary(at: Vector2, c: Controls):
	var action := "pause"
	var title := "Resume" if view.started else "Start driving"
	var note: String = "" if view.reason == view.history.cause else view.reason
	var tint := MUTED
	var disabled := false
	if view.event_race and not view.started:
		title = "Start race"
	if (view.trial or view.timing) and not view.started:
		title = "Start flying lap"
	if view.practice and not view.started:
		title = "Start corner practice"
	if not c.ready():
		action = "calibrate"
		title = "Calibrate controls"
		note = (
			Controls.Bindings.LEVER_HINT
			if c.mode == "lever"
			else "Move one control at a time when prompted."
		)
		if c.wheel:
			title = "Calibrate wheel and pedals"
			note = "Wait for the base to finish its startup movement."
	elif (view.gp and not view.gp.ready) or (view.trial and not view.trial.available):
		var feed = view.gp.feed if view.gp else view.trial.feed
		if feed.error:
			note = feed.error
			title = "Retry recording"
			action = "retry"
			tint = AMBER
		else:
			note = feed.status
			title = "Waiting for the field" if view.gp else "Loading recorded lap"
			disabled = true
	elif not c.neutral():
		note = "Centre steering, release the brake and return to idle."
		if c.wheel:
			note = "Release the pedals. Cycle any marked pedal once."
		elif c.reversing:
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
		title = "Restart flying lap" if view.trial else "Recover on track"
		action = "reset"
		note = (
			"This lap is invalid. Retry from the flying start."
			if view.trial
			else "This lap is invalid. Recover to retry the corner."
		)
		if view.interactive:
			note = "Recover behind the corner, then resume in neutral."
		tint = AMBER
	elif note.is_empty() and view.event_race:
		note = (
			"Accelerate when the five red lights go out."
			if not view.started
			else "Race clock paused."
		)
		if not view.started and view.interactive and view.interactive.sim.pit.launching:
			note = "Pit start. Wait for release before applying the throttle."
	elif note.is_empty() and view.timing:
		note = (
			"Timing starts at the stripe. Accelerate at the countdown."
			if not view.started
			else "The session clock is paused."
		)
	elif note.is_empty() and view.trial:
		note = (
			"Timing starts at the stripe after the countdown."
			if not view.started
			else "Trial paused."
		)
	elif note.is_empty() and view.practice:
		note = "Accelerate during the countdown. Timing starts at zero."
		if view.started:
			note = "Resume this attempt or restart to change your aids."
	elif note.is_empty():
		note = "Dry track   ·   %s   ·   Offline practice" % Controls.Gearbox.NAMES[c.transmission]
	draw_string(font, at + Vector2(28, 448), note, HORIZONTAL_ALIGNMENT_LEFT, 424., 14, tint)
	var rect := Rect2(at + Vector2(28, 470), Vector2(424, 54))
	if view.started and c.ready() and not view.event_race and not view.trial:
		rect.size.x = 268
		var restart := "End run" if view.timing else ("Restart" if view.practice else "New run")
		chip("restart", Rect2(at + Vector2(306, 470), Vector2(146, 54)), restart)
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
	ViewsHUD.mirror(self, view.views)
	if view.gp:
		RaceHUD.tower(self, view.gp)
	elif view.interactive:
		GameHUD.timing(self, view.interactive)
	elif view.timing:
		RunHUD.live(self, view.timing)
	elif view.trial:
		TrialHUD.timing(self, view.trial)
	elif view.practice:
		PracticeHUD.timing(self, view.practice)
	else:
		practice_time()
	chip(
		"camera",
		Rect2(size.x - 290, 26, 128, 40),
		"Rear   Q" if view.views.rear else view.views.rig.title() + "   C"
	)
	chip("pause", Rect2(size.x - 152, 26, 124, 40), "Pause   Esc")
	if view.dashboard.needs_attention or view.dashboard.feedback_lost:
		var alert := Rect2(size.x - 417, 26, 117, 40)
		box(alert, DARK, 7)
		caption(alert, "SF1000 off" if view.dashboard.needs_attention else "FFB off", 14, AMBER)
	elif view.dashboard.feedback:
		var status := Rect2(size.x - 417, 26, 117, 40)
		box(status, DARK, 7)
		var feedback = view.dashboard.feedback
		var now := Time.get_ticks_usec()
		var active: bool = (
			(
				feedback.activity
				in [feedback.Activity.STEERING, feedback.Activity.KERB, feedback.Activity.HIT]
			)
			or now < feedback.pulse_seen_until
		)
		caption(status, feedback.hud_status(now), 13, GREEN if active else MUTED)
	if car.wrong_way or car.outside:
		warning()
	elif (
		(not view.event_race or (not view.event_race.waiting() and car.running_time >= 1.))
		and (
			not view.interactive
			or (
				not view.interactive.sim.pit.locked
				and not GameHUD.RaceMessages.active(view.interactive)
			)
		)
		and (not view.trial or view.trial.countdown <= 0.)
		and (not view.timing or view.timing.countdown <= 0.)
		and (not view.practice or view.practice.countdown <= 0.)
	):
		corner(Vector2(mid - 164., 26))
	minimap(Vector2(116, size.y - 122.))
	Aids.feedback(self, Vector2(size.x - 364., size.y - 194.))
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
	if view.interactive and GameHUD.RaceMessages.active(view.interactive):
		rect.position.y = size.y - 167.
	box(rect, Color("ad2037"))
	caption(
		rect,
		(
			("Wrong way" if view.car.wrong_way else "Off track")
			+ (
				"     /     R to retry"
				if view.trial or view.practice or view.timing
				else "     /     R to recover"
			)
		),
		16
	)


func corner(at: Vector2):
	var cue: BrakeCue = view.cue
	if cue.turn.is_empty():
		return
	var c: Controls = view.controls
	var key := "S" if c.keyboard else ("PEDAL" if c.wheel else "B%d" % c.binding.brake)
	# Keep the brake instruction visible if the navigation arrow has
	# already advanced beyond the last corner of this practice section.
	if (
		view.practice
		and not view.practice.includes_turn(cue.turn)
		and cue.stage not in [BrakeCue.Stage.BRAKE, BrakeCue.Stage.HOLD]
	):
		var release := key if cue.stage == BrakeCue.Stage.RELEASE and view.car.manual_brake else ""
		PracticeHUD.finish_card(self, view.practice, at, release)
		return
	var instruction := "BRAKE ASSIST" if cue.automatic else "MANUAL BRAKE"
	var color := MUTED
	var tile := SURFACE
	match cue.stage:
		BrakeCue.Stage.PREPARE:
			instruction = "AUTO READY" if cue.automatic else "READY   " + key
			color = AMBER
			tile = Color("93560d")
		BrakeCue.Stage.BRAKE, BrakeCue.Stage.HOLD:
			instruction = ("BRAKE   " if cue.stage == BrakeCue.Stage.BRAKE else "HOLD   ") + key
			color = RED
			tile = Color("d6263e")
		BrakeCue.Stage.RELEASE:
			instruction = "RELEASE   " + key
			color = GREEN
			tile = Color("137158")
		BrakeCue.Stage.AUTO:
			instruction = "AUTO BRAKE"
			color = AMBER
			tile = Color("93560d")
	box(Rect2(at, Vector2(328, 74)), DARK)
	box(Rect2(at + Vector2(10, 10), Vector2(54, 54)), tile, 8)
	var s: float = cue.turn[1]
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
	var metres := "%d m" % (roundi(maxf(0., cue.distance) / 5.) * 5)
	# Keep long names such as Michael Schumacher clear of the distance.
	var name_size := 17
	var available := (
		311. - 78. - 10. - bold.get_string_size(metres, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	)
	while (
		name_size > 12
		and (
			bold.get_string_size(cue.turn[2], HORIZONTAL_ALIGNMENT_LEFT, -1, name_size).x
			> available
		)
	):
		name_size -= 1
	label(at + Vector2(78, 30), cue.turn[2], name_size, PAPER, true)
	label(at + Vector2(78, 55), instruction, 15, color, true)
	draw_string(bold, at + Vector2(227, 30), metres, HORIZONTAL_ALIGNMENT_RIGHT, 84, 16, PAPER)
	draw_string(
		font,
		at + Vector2(227, 55),
		"%d km/h" % cue.target,
		HORIZONTAL_ALIGNMENT_RIGHT,
		84,
		15,
		MUTED
	)


func draw_track(which: int):
	draw_polyline(route, RAIL, 7., true)
	draw_polyline(route, PAPER, 2.5, true)
	if which >= 0:
		var path := segments[which]
		draw_polyline(path, GREEN, 5., true)
		draw_circle(path[0], 4., GREEN, true, -1., true)
		draw_rect(Rect2(path[-1] - Vector2(3, 3), Vector2(6, 6)), PAPER)


func minimap(at: Vector2):
	box(Rect2(at - Vector2(88, 94), Vector2(176, 188)), DARK, 15)
	draw_set_transform(at)
	draw_track(view.practice.index if view.practice else -1)
	var turn: Array = view.track.next_turn(view.car.station)
	if not view.practice or view.practice.includes_turn(turn):
		draw_circle(map_point(view.track.points[turn[0]]), 4., AMBER, true, -1, true)
	if view.event_race:
		var field = view.gp.opponents if view.gp else view.interactive
		if view.interactive:
			GameHUD.RaceMessages.signals(self, view.interactive)
		for n in field.dots:
			var point := map_point(field.dots[n])
			draw_circle(point, 4.2, DARK, true, -1, true)
			var team: Color = (
				RaceHUD.REF
				if view.gp and n == RaceHUD.Standings.SEAT
				else view.event_race.board.field[n].color
			)
			draw_circle(point, 3.1, team, true, -1, true)
	var dot := map_point(view.car.position)
	if view.trial and view.trial.ghost.visible:
		draw_circle(
			map_point(Track.flat(view.trial.ghost.position)), 5., TrialHUD.BLUE, true, -1., true
		)
	draw_circle(dot, 8., DARK, true, -1, true)
	draw_circle(dot, 6., Color(view.track.roster.drivers[view.number].color), true, -1, true)
	draw_circle(dot, 2.5, Color.WHITE, true, -1, true)
	draw_set_transform(Vector2.ZERO)


func instruments(at: Vector2):
	var car = view.car
	var gearbox: Controls.Gearbox = car.gearbox
	box(Rect2(at, Vector2(336, 166)), DARK)
	var lights := gearbox.lights()
	for i in 14:
		var color: Color = GREEN if i < 7 else (AMBER if i < 11 else RED)
		var lit := lights > 0 and lights >= i * 100. / 13.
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
	var hint: String = Controls.Gearbox.SHORT[gearbox.mode].to_upper()
	var suggested := gearbox.suggested()
	if gearbox.guided:
		hint = "PIT"
	elif suggested:
		hint = ("UP  " if suggested > car.gear else "DOWN  ") + str(suggested)
	label(at + Vector2(242, 54), hint, 14, GREEN if suggested else PAPER, true)
	label(at + Vector2(242, 91), "KM/H", 18, MUTED, true)
	pedals(at + Vector2(20, 130), Vector3(car.steer, car.throttle, car.brake), 296.)
