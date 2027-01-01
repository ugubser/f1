extends RefCounted
## Setup and feedback for the three independent driving aids.
const Assistance = preload("res://drive/assistance.gd")
const Controls = preload("res://drive/controls.gd")
const Surface = preload("res://drive/surface.gd")
const OPTIONS := [
	["Steering", "steering_help", Assistance.STEERING, [2, 1, 0]],
	["Corner braking", "braking_help", Assistance.BRAKING, [2, 1, 0]],
	["Power return", "power_return", Controls.RETURN_NAMES, [0, 1, 2]],
]
const EXPLAIN := [
	[
		"You steer through every corner.",
		"Helps steady small corrections on the straights.",
		"Choose a line. Release the steering to follow the middle of the track."
	],
	[
		"Use the brake yourself. The turn marker shows when to slow down.",
		"Brakes later and carries more speed through the bends.",
		"Automatically slows for each bend. You can always brake earlier."
	],
	[
		"Brings the power back gently over about a second.",
		"Restores power smoothly to your current throttle setting.",
		"Responds quickly when you release the brake."
	],
]


static func settings(ui):
	var at := Vector2(ui.size.x - 700., 94.)
	var c: Controls = ui.view.controls
	var locked: bool = ui.view.aids_locked
	ui.box(Rect2(at, Vector2(660, 207)), ui.PANEL, 16)
	ui.label(at + Vector2(22, 28), "DRIVER AIDS", 14, ui.PAPER, true)
	var note := "Hold the brake to cut power. Release it to return to your throttle setting."
	if locked:
		note = (
			"You can change the aids before your next run."
			if ui.view.timing
			else "Restart to change aids. Each combination has its own record."
		)
	var hint := "Locked during a timed run" if locked else "Point to a setting to see what it does"
	ui.draw_string(
		ui.font, at + Vector2(240, 28), hint, HORIZONTAL_ALIGNMENT_RIGHT, 396, 14, ui.MUTED
	)
	for i in OPTIONS.size():
		var row: Array = OPTIONS[i]
		var origin := at + Vector2(22, 43 + i * 43)
		var current: int = c.get(row[1])
		ui.label(origin + Vector2(0, 23), row[0], 16, ui.PAPER, true)
		for j in 3:
			var level: int = row[3][j]
			var rect := Rect2(origin + Vector2(174 + 150 * j, 0), Vector2(142, 35))
			var action := "%s/%d" % [row[1], level]
			var selected := level == current
			var tint: Color = Color("16473e") if selected else ui.SURFACE
			ui.box(rect, tint, 7)
			ui.caption(rect, row[2][level], 15, ui.GREEN if selected else ui.MUTED)
			if not locked:
				ui.button(action, rect)
				if ui.hover == action:
					note = EXPLAIN[i][level]
	ui.label(at + Vector2(22, 190), note, 14, ui.MUTED)


static func lesson(ui):
	var at := Vector2(ui.size.x - 700., ui.size.y - 222.)
	var c: Controls = ui.view.controls
	var p = ui.view.practice
	ui.box(Rect2(at, Vector2(660, 188)), ui.PANEL, 16)
	var mode := "SOLO PRACTICE     /     OFFLINE"
	var title := "You control the throttle" if c.braking_help else "You control the pedals"
	if p:
		mode = (
			"CORNER PRACTICE     /     %s     /     %d M"
			% [p.section.turns, p.section.finish - p.section.start]
		)
		title = "%s   ·   %d km/h start" % [p.section.name, p.section.kmh]
	if ui.view.warmup:
		mode = "WARM-UP     /     DRY TRACK     /     %d-LAP RACE" % ui.view.warmup.laps
	ui.label(at + Vector2(22, 30), mode, 13, ui.MUTED, true)
	ui.label(at + Vector2(21, 64), title, 23, ui.PAPER, true)
	var gas := "Hold W to accelerate."
	var brake := "Hold S to brake. Release S to restore power."
	var line := "Use A and D"
	if c.wheel or ui.view.dashboard.base.pending or ui.view.dashboard.recoverable(c):
		gas = "Use the right pedal to accelerate."
		brake = "Press the brake to slow down and cut power."
		line = "Turn the wheel"
	elif not c.keyboard:
		gas = "Leave the lever forward." if c.mode == "lever" else "Push the stick forward."
		brake = (
			"Hold B%d to brake. Release to restore power." % c.binding.brake
			if c.binding
			else "Calibrate a brake button to get started."
		)
		line = "Move left and right" if c.sideways else "Twist the grip"
	ui.label(at + Vector2(22, 96), gas, 16, ui.PAPER)
	ui.label(at + Vector2(22, 123), brake, 16, ui.PAPER)
	var help := " to choose your line." if c.steering_help == 2 else " to steer into each bend."
	ui.label(at + Vector2(22, 156), line + help, 16, ui.GREEN)
	ui.draw_rect(Rect2(at + Vector2(436, 21), Vector2(1, 146)), ui.RAIL)
	ui.draw_set_transform(at + Vector2(548, 67), 0., Vector2.ONE * .68)
	ui.draw_track(p.index if p else -1)
	ui.draw_set_transform(Vector2.ZERO)
	var choose := "Change corner   P" if p else "Choose corner   P"
	var rect := Rect2(at + Vector2(456, 129), Vector2(184, 40))
	if ui.view.warmup:
		ui.chip("return_grid", rect, "Return to grid   P", true)
	else:
		ui.chip("choose", rect, choose)


static func feedback(ui, at: Vector2):
	var car = ui.view.car
	var aid = car.assist
	var message := ""
	var tint: Color = ui.MUTED
	if car.impact_time > 0.:
		message = "BARRIER CONTACT"
		tint = ui.RED
	elif car.gearbox.rejected:
		message = car.gearbox.notice.to_upper()
		tint = ui.RED
	elif car.manual_brake:
		message = "BRAKING    ·    POWER CUT"
		tint = ui.RED
	elif ui.view.controls.clutch > .025:
		message = "CLUTCH    ·    %d%%" % roundi(100. * ui.view.controls.clutch)
		tint = ui.AMBER
	elif ui.view.interactive and ui.view.interactive.sim.pit.locked:
		var pit = ui.view.interactive.sim.pit
		message = "PIT ENTRY"
		if pit.in_lane:
			message = "GUIDED PIT LANE"
		if pit.limited:
			message = "LIMITER    ·    %d KM/H" % pit.course.track.pit_kmh
		if pit.driver.stopped and not pit.clear_to_go:
			message = "PIT STOP    ·    HOLD"
		tint = ui.AMBER
	elif ui.view.interactive and ui.view.interactive.sim.player.protected:
		message = "RACE CONTROL    ·    AUTO PACE"
		tint = ui.AMBER
	elif car.gearbox.limited:
		message = "REV LIMIT" if car.gear == car.gearbox.TOP else "REV LIMIT    ·    SHIFT UP"
		tint = ui.RED
	elif car.gearbox.notice:
		message = car.gearbox.notice.to_upper()
		tint = ui.GREEN
	elif aid.brake_request > .03:
		message = "CORNER BRAKING"
		tint = ui.AMBER
	elif car.brake > .03:
		message = "BRAKE RELEASE"
		tint = ui.AMBER
	elif car.tyres.kind > Surface.Kind.ROAD:
		message = Surface.NAMES[car.tyres.kind]
		tint = ui.AMBER
	elif car.returning_power and car.throttle > .01:
		message = "POWER RETURN"
		tint = ui.GREEN
	elif aid.limiting:
		message = "CORNER SPEED"
		tint = ui.AMBER
	elif absf(car.tyres.rear_slip) > .018:
		message = "REAR SLIP"
		tint = ui.AMBER
	elif car.tyres.understeer > .15:
		message = "UNDERSTEER"
		tint = ui.AMBER
	else:
		var steer: String = Assistance.STEERING[aid.steering] if aid.steering else "Manual"
		var brakes: String = (
			Assistance.BRAKING[aid.braking] + " braking" if aid.braking else "Manual braking"
		)
		message = steer + "   ·   " + brakes if aid.steering or aid.braking else "Manual driving"
	var rect := Rect2(at - Vector2(0, 47), Vector2(336, 39))
	ui.box(rect, ui.DARK, 9)
	ui.label(rect.position + Vector2(14, 25), message, 13, tint, true)
	var c: Controls = ui.view.controls
	var title := "LEVER" if not c.keyboard and c.mode == "lever" else "INPUT"
	if c.wheel:
		title = "GAS"
	ui.draw_string(
		ui.bold,
		rect.position + Vector2(220, 25),
		"%s  %d%%" % [title, roundi(100. * c.lever_demand)],
		HORIZONTAL_ALIGNMENT_RIGHT,
		102,
		13,
		ui.MUTED
	)
