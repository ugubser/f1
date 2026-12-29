extends RefCounted
## Wheel-specific sections of the Drive setup sheet.
const Controls = preload("res://drive/controls.gd")
const Calibration = preload("res://drive/calibration.gd")
const WheelButtons = preload("res://drive/wheel_buttons.gd")
const STEPS := ["Centre", "Left", "Right", "Throttle", "Brake", "Clutch"]
const HINTS := [
	"Centre the wheel, take your feet off and set centre.",
	"Try a half turn. This becomes full left in the car.",
	"Use the same comfortable turn in the other direction.",
	"Keep the wheel still. Move one pedal at a time.",
	"Press as hard as you want for maximum braking.",
	"Optional. The clutch reduces power to the wheels."
]


static func inputs(ui, at: Vector2, c: Controls):
	var b := c.binding
	if not b:
		ui.label(at + Vector2(28, 221), "Check the wheel and pedals", 20, ui.PAPER, true)
		ui.label(
			at + Vector2(28, 253), "Move each control and watch the signals below.", 15, ui.MUTED
		)
		ui.axes(at + Vector2(28, 287), c)
		ui.label(at + Vector2(28, 364), "The pedals should each move a bar.", 15, ui.PAPER)
		ui.label(at + Vector2(28, 392), "No movement? Open Check Wheel.command.", 15, ui.MUTED)
		if ui.view.force_tests:
			ui.chip("force_tests", Rect2(at + Vector2(324, 194), Vector2(128, 35)), "Force tests   ›")
		return
	if ui.view.force_tests:
		ui.chip("calibrate", Rect2(at + Vector2(28, 194), Vector2(104, 35)), "Recalibrate")
		ui.chip("recentre", Rect2(at + Vector2(140, 194), Vector2(87, 35)), "Recentre")
		ui.chip("wheel_buttons", Rect2(at + Vector2(235, 194), Vector2(93, 35)), "Buttons   ›")
		ui.chip("force_tests", Rect2(at + Vector2(336, 194), Vector2(116, 35)), "Force tests   ›")
	else:
		ui.chip("calibrate", Rect2(at + Vector2(28, 194), Vector2(133, 35)), "Recalibrate")
		ui.chip("recentre", Rect2(at + Vector2(169, 194), Vector2(105, 35)), "Recentre")
		ui.chip("wheel_buttons", Rect2(at + Vector2(282, 194), Vector2(170, 35)), "Wheel buttons   ›")
	var channels := [b.steering, b.throttle, b.pedals.brake, b.pedals.clutch]
	var amounts := [c.value.x, c.lever_demand, c.value.z, c.clutch]
	var colors := [ui.PAPER, ui.GREEN, ui.RED, ui.AMBER]
	for i in 4:
		var axis: int = channels[i]
		var pos := at + Vector2(28, 250 + i * 26)
		var amount: float = amounts[i]
		var name: String = ["Steering", "Throttle", "Brake", "Clutch"][i]
		ui.label(pos, name, 14, ui.PAPER if axis >= 0 else ui.MUTED, true)
		ui.label(pos + Vector2(93, 0), "A%d" % axis if axis >= 0 else "—", 13, ui.MUTED)
		var rail := Rect2(pos + Vector2(130, -9), Vector2(228, 7))
		ui.draw_rect(rail, ui.RAIL)
		var start := 114. if i == 0 else 0.
		var width := (228. - start) * amount
		var origin := rail.position + Vector2(start + minf(0., width), 0.)
		ui.draw_rect(Rect2(origin, Vector2(absf(width), 7)), colors[i])
		if i == 0:
			ui.draw_rect(Rect2(rail.position + Vector2(113, -3), Vector2(2, 13)), ui.PAPER)
		var title := "%d%%" % roundi(absf(amount) * 100.) if axis >= 0 else "Off"
		if i == 0 and absf(amount) >= .005:
			title = ("L " if amount < 0. else "R ") + title
		ui.draw_string(
			ui.bold, pos + Vector2(360, 0), title, HORIZONTAL_ALIGNMENT_RIGHT, 64, 14, ui.PAPER
		)
	var message := c.notice
	var tint: Color = ui.GREEN
	if c.value.z > 0.:
		message = "Braking   ·   Engine power cut"
		tint = ui.RED
	elif c.clutch > 0.:
		message = "Clutch in   ·   Drive power %d%%" % roundi(c.value.y * 100.)
		tint = ui.AMBER
	elif b.throttle == b.pedals.brake and not message:
		message = "Shared pedal axis   ·   One pedal at a time"
		tint = ui.AMBER
	elif not message:
		message = "Automatic gears   ·   Check all inputs before driving."
	ui.label(at + Vector2(28, 357), message, 14, tint)


static func calibration(ui, at: Vector2, c: Controls):
	var wizard := c.wizard
	var step := wizard.step
	for i in STEPS.size():
		var x := at + Vector2(28 + 72 * i, 164)
		var color: Color = ui.GREEN if i < step else (ui.RED if i == step else ui.RAIL)
		ui.draw_rect(Rect2(x, Vector2(64, 4)), color)
		ui.label(x + Vector2(0, 24), STEPS[i], 13, ui.PAPER if i == step else ui.MUTED, true)
	ui.label(at + Vector2(28, 235), wizard.prompt(), 19, ui.PAPER, true)
	ui.label(at + Vector2(28, 266), HINTS[step], 15, ui.MUTED)
	var text := wizard.message
	if step == Calibration.Step.REST:
		text = "Ready to set centre" if wizard.quiet >= .4 else "Keep the controls still…"
	elif not text:
		text = "Waiting for movement…"
	ui.label(at + Vector2(28, 308), text, 15, ui.GREEN)
	ui.axes(at + Vector2(28, 343), c)
	var held := "None" if c.buttons.is_empty() else str(c.buttons)
	ui.draw_string(
		ui.font,
		at + Vector2(28, 418),
		"Buttons held     " + held,
		HORIZONTAL_ALIGNMENT_LEFT,
		424,
		14,
		ui.MUTED
	)
	ui.chip("cancel", Rect2(at + Vector2(28, 470), Vector2(110, 51)), "Cancel")
	var confirm := step in [Calibration.Step.REST, Calibration.Step.CLUTCH]
	if step != Calibration.Step.REST:
		ui.chip(
			"calibrate",
			Rect2(at + Vector2(146, 470), Vector2(128 if confirm else 306, 51)),
			"Start over"
		)
	if confirm:
		var centre := step == Calibration.Step.REST
		var rect := Rect2(
			at + Vector2(146 if centre else 282, 470), Vector2(306 if centre else 170, 51)
		)
		if centre and wizard.quiet < .4:
			ui.box(rect, ui.SURFACE, 7)
			ui.caption(rect, "Set centre", 14, ui.MUTED)
		else:
			ui.chip("confirm", rect, "Set centre   ·   Enter" if centre else "Skip clutch", true)


static func buttons(ui, editor: WheelButtons):
	var c: Controls = ui.view.controls
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), Color(0., .018, .05, .55))
	var at: Vector2 = (ui.size - Vector2(558, 580)) * .5
	ui.box(Rect2(at, Vector2(558, 580)), ui.PANEL, 18)
	ui.label(at + Vector2(30, 39), "WHEEL BUTTONS     /     AUTOMATIC GEARS", 14, ui.GREEN, true)
	ui.draw_string(
		ui.bold, at + Vector2(28, 79), c.name, HORIZONTAL_ALIGNMENT_LEFT, 502, 23, ui.PAPER
	)
	ui.label(
		at + Vector2(30, 110), "Choose an action, then press a button or paddle.", 16, ui.MUTED
	)
	var index := 0
	for key in Controls.BUTTONS:
		var origin := at + Vector2(30, 135 + 53 * index)
		var id := c.auxiliary(key)
		var active: bool = key == editor.listening
		var down := id >= 0 and Input.is_joy_button_pressed(c.device, id)
		var name: String = Controls.BUTTONS[key]
		if key == "rear_button":
			name += "   ·   hold"
		ui.label(origin + Vector2(0, 26), name, 17, ui.GREEN if down else ui.PAPER, true)
		ui.label(
			origin + Vector2(177, 26), "Interactive" if index >= 3 else "All modes", 14, ui.MUTED
		)
		var label := "Button %d" % id if id >= 0 else "Assign   +"
		ui.chip(
			key,
			Rect2(origin + Vector2(301, 0), Vector2(197, 40)),
			"Press on wheel…" if active else label,
			active
		)
		index += 1
	var hint := editor.note
	if not hint:
		hint = (
			"Esc cancels this assignment."
			if editor.listening
			else "Press a mapped button to check it here."
		)
	ui.label(at + Vector2(30, 479), hint, 15, ui.AMBER if editor.note else ui.MUTED)
	if editor.listening:
		ui.chip("wheel_clear", Rect2(at + Vector2(30, 503), Vector2(212, 46)), "Clear assignment")
	ui.chip("wheel_done", Rect2(at + Vector2(315, 503), Vector2(213, 46)), "Done", true)
