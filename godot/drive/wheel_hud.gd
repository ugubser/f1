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
	var waiting := [
		false,
		c.awaiting_pedal(b.throttle, b.idle),
		c.awaiting_pedal(b.pedals.brake, b.pedals.released),
		c.awaiting_pedal(b.pedals.clutch, b.pedals.engaged)
	]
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
		if waiting[i]:
			ui.draw_string(
				ui.bold, pos + Vector2(360, 0), "Press", HORIZONTAL_ALIGNMENT_RIGHT, 64, 14, ui.AMBER
			)
			continue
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
	if true in waiting:
		message = "Press and release each marked pedal once."
		tint = ui.AMBER
	elif c.value.z > 0.:
		message = "Braking   ·   Engine power cut"
		tint = ui.RED
	elif c.clutch > 0.:
		message = "Clutch in   ·   Drive power %d%%" % roundi(c.value.y * 100.)
		tint = ui.AMBER
	elif b.throttle == b.pedals.brake and not message:
		message = "Shared pedal axis   ·   One pedal at a time"
		tint = ui.AMBER
	elif not message:
		message = Controls.Gearbox.NAMES[c.transmission] + "   ·   Check all inputs before driving."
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
	var bindable := c.ready() and not c.keyboard
	var actions := Controls.BUTTONS.keys() if c.wheel else WheelButtons.PADDLES.keys()
	var size := Vector2(680, 334 + 47 * actions.size() if bindable else 326)
	var at: Vector2 = (ui.size - size) * .5
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), Color(.01, .02, .05, .6))
	ui.box(Rect2(at, size), ui.PANEL, 18)
	ui.label(at + Vector2(32, 38), "DRIVE     /     CONTROLS", 14, ui.GREEN, true)
	ui.draw_string(
		ui.bold, at + Vector2(250, 38), c.name, HORIZONTAL_ALIGNMENT_RIGHT, 398, 15, ui.MUTED
	)
	ui.label(at + Vector2(31, 79), "Gearbox", 29, ui.PAPER, true)
	var locked: bool = ui.view.aids_locked
	if locked:
		ui.label(
			at + Vector2(206, 77), "Restart this attempt to change gearbox mode.", 15, ui.AMBER
		)
	for i in Controls.Gearbox.NAMES.size():
		var rect := Rect2(at + Vector2(32 + i * 208, 99), Vector2(200, 44))
		var name: String = Controls.Gearbox.NAMES[i]
		if locked:
			ui.box(rect, ui.SURFACE, 8)
			ui.caption(rect, name, 15, ui.GREEN if i == c.transmission else ui.MUTED)
		else:
			ui.chip("transmission/%d" % i, rect, name, i == c.transmission)
	var description: String = [
		"The car shifts both ways. Manual shifting is off.",
		"Shift up when the lights fill. The car downshifts and shifts up at the limit.",
		"You choose each gear. Unsafe downshifts are blocked."
	][c.transmission]
	ui.label(at + Vector2(32, 176), description, 16, ui.PAPER)
	var hint := "Z   Downshift        X   Upshift        ·        Available in both manual modes"
	if bindable:
		var control := "a paddle or button" if c.wheel else "a spare button"
		ui.label(at + Vector2(32, 211), "Choose an action, then press %s." % control, 15, ui.MUTED)
		_mappings(ui, at + Vector2(32, 232), editor, c, actions)
		hint = "Press a mapped button to test it here."
		if editor.listening:
			hint = "Esc cancels this assignment."
		if editor.note:
			hint = editor.note
	elif not c.keyboard:
		hint = "Calibrate the controller to assign shift buttons. Z and X also work."
	ui.label(at + Vector2(32, size.y - 88), hint, 15, ui.AMBER if editor.note else ui.MUTED)
	if editor.listening:
		ui.chip(
			"wheel_clear",
			Rect2(at + Vector2(32, size.y - 70), Vector2(212, 44)),
			"Clear assignment"
		)
	ui.chip(
		"wheel_done",
		Rect2(at + Vector2(448, size.y - 70), Vector2(200, 44)),
		"Done   ·   Esc",
		true
	)


static func _mappings(ui, at: Vector2, editor: WheelButtons, c: Controls, keys: Array):
	var hints := {
		"down_button": "Z  ·  Left paddle" if c.wheel else "Z",
		"up_button": "X  ·  Right paddle" if c.wheel else "X",
		"pause_button": "Space",
		"camera_button": "C",
		"rear_button": "Hold Q",
		"pit_button": "P  ·  Menu when paused",
		"tyre_button": "T  ·  Race / Campaign",
		"advice_button": "B  ·  Race / Campaign"
	}
	for i in keys.size():
		var key: String = keys[i]
		var origin := at + Vector2(0, 47 * i)
		var id := c.auxiliary(key)
		var active := key == editor.listening
		var down := id >= 0 and Input.is_joy_button_pressed(c.device, id)
		ui.label(
			origin + Vector2(0, 26), Controls.BUTTONS[key], 17, ui.GREEN if down else ui.PAPER, true
		)
		ui.label(origin + Vector2(202, 26), hints[key], 15, ui.MUTED)
		var title := "Button %d" % id if id >= 0 else "Assign   +"
		ui.chip(
			key,
			Rect2(origin + Vector2(416, 0), Vector2(200, 39)),
			"Press a button…" if active else title,
			active
		)
