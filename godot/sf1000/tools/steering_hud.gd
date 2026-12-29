extends RefCounted
## Paused Drive overlay. Positions use the native half-axis, before the
## calibration curve. Driver request percentages are not torque readings.
const SIZE := Vector2(700, 604)
const OPTIONS := {
	"baseline": ["Baseline", "No added force", "Start baseline"],
	"spring": ["Centring spring", "Pulls towards centre", "Prepare spring"],
	"damper": ["Damping", "Resists movement", "Prepare damping"],
}
# Visual cues only. Neither the timer nor a particular turn triggers output.
const CUES := [700, 2100, 3550]
const GUIDANCE := {
	"baseline": [
		"Notice the normal resistance of the wheel.",
		"Feel how much effort it takes to hold the wheel still.",
		"Notice how much the wheel helps or resists the return.",
	],
	"spring": [
		"Feel for a pull towards centre as you turn away from it.",
		"The pull towards centre should continue even while you hold still.",
		"The spring should help on the way back. Guide it with both hands.",
	],
	"damper": [
		"Feel for extra resistance as you turn.",
		"The extra resistance should ease as soon as you stop moving.",
		"Damping should resist the return too, then ease when you stop.",
	],
}
const HELP := {
	"idle": ["Ready to test", "Prepare the test, then follow the paddle prompts. No force yet."],
	"countdown": ["Take both grips", "Start near centre. Follow the same movement for each test."],
	"display": ["Pausing the dashboard", "Waiting for the USB display to close."],
	"wheel": ["Select the TS-XW", "Return to setup and choose the wheel and pedals."],
	"checking": ["Checking the wheel", "Release the paddles and buttons. Keep the wheel near centre."],
	"clear": ["Release all buttons", "Let go of the paddles. Keep both hands on the grips."],
	"tap": ["Tap one gear paddle", "Press and release it once. This identifies the switch without force."],
	"release": ["Release the paddle", "The first tap checks the switch. Wait for the next prompt."],
	"rest": ["Paddle detected", "Keep both hands on the grips. Bring the wheel near centre."],
	"centre": ["Return near centre", "Release the paddle, then bring the wheel into the centre band."],
	"hold": ["Hold that same paddle", "Stay in the green centre band. The test starts while held."],
	"holding": ["Keep holding", "Stay near centre until the test is active."],
	"stopping": ["Stopping the test", "Release the paddle. Waiting for the USB stop commands."],
	"done": ["Time limit reached", "Release the paddle. Check that the force has ended."],
	"released": ["Stopped on release", "Check that the force has ended before preparing another test."],
	"cancelled": ["Test cancelled", "Release the paddle. Prepare again when ready."],
	"timeout": ["Paddle check timed out", "Prepare again when you are ready to use a gear paddle."],
	"stale": ["Wheel signal paused", "No fresh input within 325 ms. Check the USB connection."],
	"delayed": ["Delayed wheel input", "A timestamp was invalid or too old. Check the USB connection."],
	"input": ["No usable input", "Check the USB connection and the TS-XW wheel mode."],
	"travel": ["Steering limit reached", "Keep the turn inside the marked range next time."],
	"jump": ["Sudden steering change", "Stop and check the wheel before trying again."],
	"buttons": ["Another button was pressed", "Use only the gear paddle you selected."],
	"disconnected": ["Wheel disconnected", "Check the base and USB connection before trying again."],
	"unavailable": ["Wheel unavailable", "Connect one TS-XW in wheel mode and close other wheel apps."],
	"busy": ["Wheel in use", "Close any other display or force feedback helpers."],
	"focus": ["Drive lost focus", "Keep Drive in front and prepare a new test."],
	"heartbeat": ["Drive stopped responding", "The helper stopped the test when Drive missed its check-in."],
	"late": ["USB timing interrupted", "The helper missed a deadline and stopped the test."],
	"write_failed": ["USB request failed", "Check that the force has stopped and check the connection."],
	"cut_power": ["Stop unconfirmed", "Disconnect mains power immediately. Quit Drive before testing again."],
}


static func cue(kind: String, ms: int) -> Array:
	if ms < CUES[0]:
		return [OPTIONS[kind][0] + " active", "Start near centre. Keep both hands on the grips."]
	var i := 0 if ms < CUES[1] else (1 if ms < CUES[2] else 2)
	var title: String = ["Turn gently to one side", "Hold slightly off centre", "Ease back to centre"][i]
	return [title, GUIDANCE[kind][i]]


static func draw(ui, test):
	var at: Vector2 = (ui.size - SIZE) * .5
	ui.draw_rect(Rect2(Vector2.ZERO, ui.size), Color(.0, .015, .04, .63))
	ui.box(Rect2(at, SIZE), ui.PANEL, 18)
	ui.label(at + Vector2(32, 35), "TS-XW    /    SF1000", 14, ui.GREEN, true)
	ui.label(at + Vector2(30, 76), "Steering feedback", 32, ui.PAPER, true)
	var tag := Rect2(at + Vector2(524, 30), Vector2(144, 32))
	ui.box(tag, ui.SURFACE, 16)
	for x in [17, 22]:
		ui.draw_rect(Rect2(tag.position + Vector2(x, 11), Vector2(3, 10)), ui.AMBER)
	ui.label(tag.position + Vector2(36, 21), "Drive paused", 14, ui.PAPER, true)

	var baseline: bool = test.effect == "baseline"
	var left := 32
	for kind in OPTIONS:
		option(ui, at + Vector2(left, 100), kind, test)
		left += 216
	var stage: String = test.stage
	if not test.locked and not test.active:
		if test.waiting_display:
			stage = "display"
		elif not test.selected(ui.view.controls):
			stage = "wheel"
		elif not ui.view.focused:
			stage = "focus"
	var active := stage == "active"
	var finished := stage in ["done", "released"]
	var tint: Color = ui.RED if test.locked else ui.GREEN
	if stage in ["cancelled", "timeout", "stale", "delayed", "jump", "travel", "buttons",
			"input", "focus", "busy", "unavailable", "wheel", "write_failed", "disconnected",
			"heartbeat", "late"]:
		tint = ui.AMBER
	var lines: Array = HELP.get(stage, HELP.idle)
	if active:
		lines = cue(test.effect, test.elapsed)
	elif stage == "idle" and baseline:
		lines = ["Feel the wheel first", "Follow a five-second guide without added force. No paddle needed."]
	elif stage == "idle" and test.effect == "spring":
		lines = ["Ready to test", "Compare with Baseline. A spring should pull even when you hold still."]
	elif stage == "idle" and test.effect == "damper":
		lines = ["Ready to test", "Compare with Baseline. Damping should ease when you hold still."]
	elif stage == "done" and baseline:
		lines = ["Baseline complete", "Choose Spring or Damping. Repeat the same small turn, hold and return."]
	elif stage == "cancelled" and baseline:
		lines = ["Baseline cancelled", "No force was requested. Start the guide again when ready."]
	ui.label(at + Vector2(32, 229), lines[0], 24, tint, true)
	ui.label(at + Vector2(32, 257), lines[1], 16, ui.PAPER)
	if finished and not baseline:
		ui.label(at + Vector2(492, 226), "%d/2 stops accepted" % test.stops, 15, ui.MUTED, true)
	meter(ui, at + Vector2(32, 281), test, active)
	var info := "Secure the base. Keep both hands on the grips. Release the paddle to stop."
	if baseline:
		info = "Secure the base. Keep both hands on the grips. No paddle needed for Baseline."
	ui.label(at + Vector2(32, 470), info, 15, ui.PAPER)
	ui.label(at + Vector2(32, 494), "If the wheel behaves abnormally or force continues, disconnect mains power.", 15, ui.AMBER)
	var back := Rect2(at + Vector2(32, 526), Vector2(180, 48))
	var primary := Rect2(at + Vector2(352, 526), Vector2(316, 48))
	if test.active:
		ui.label(at + Vector2(32, 556), "Esc or Space stops the test", 15, ui.MUTED, true)
		if test.finished or test.ending:
			ui.box(primary, ui.SURFACE, 7)
			ui.caption(primary, "Finishing…", 15, ui.MUTED)
		else:
			ui.chip("bench_stop", primary, "Stop test     Esc", true)
	else:
		ui.chip("bench_back", back, "Back to setup     Esc")
		var title: String = OPTIONS[test.effect][2]
		if test.available(ui.view):
			ui.chip("bench_prepare", primary, title, true)
		else:
			ui.box(primary, ui.SURFACE, 7)
			ui.caption(primary, "Tests disabled" if test.locked else title, 14, ui.MUTED)


static func option(ui, at: Vector2, kind: String, test):
	var selected: bool = kind == test.effect
	var rect := Rect2(at, Vector2(204, 82))
	var ink: Color = ui.GREEN if selected else ui.MUTED
	ui.box(rect, Color("153533") if selected else ui.SURFACE, 10)
	if not test.active and not test.locked:
		ui.button("bench_" + kind, rect)
	if selected:
		var border := StyleBoxFlat.new()
		border.draw_center = false
		border.set_border_width_all(2)
		border.set_corner_radius_all(10)
		border.border_color = ink
		ui.draw_style_box(border, rect)
	var origin := at + Vector2(16, 28)
	if kind == "spring":
		var points := PackedVector2Array()
		for i in 11:
			points.append(origin + Vector2(i * 3, 0 if i in [0, 10] else (7 if i % 2 else -7)))
		ui.draw_polyline(points, ink, 2., true)
	elif kind == "baseline":
		ui.draw_line(origin, origin + Vector2(30, 0), ink, 2., true)
		ui.draw_circle(origin + Vector2(15, 0), 5, ink, true, -1, true)
	else:
		ui.draw_line(origin, origin + Vector2(14, 0), ink, 2.)
		ui.draw_line(origin + Vector2(14, -5), origin + Vector2(14, 5), ink, 2.)
		ui.draw_polyline(PackedVector2Array([origin + Vector2(7, -8), origin + Vector2(23, -8),
			origin + Vector2(23, 8), origin + Vector2(7, 8)]), ink, 2., true)
		ui.draw_line(origin + Vector2(23, 0), origin + Vector2(30, 0), ink, 2.)
	ui.label(at + Vector2(56, 34), OPTIONS[kind][0], 17, ui.PAPER, true)
	ui.label(at + Vector2(16, 61), OPTIONS[kind][1], 14, ink)
	if test.result.get(kind, {}).get("stage", "") in ["done", "released"]:
		ui.draw_polyline(PackedVector2Array([at + Vector2(171, 56), at + Vector2(176, 61),
			at + Vector2(187, 49)]), ui.GREEN, 2.5, true)


static func meter(ui, at: Vector2, test, active: bool):
	ui.box(Rect2(at, Vector2(636, 160)), ui.SURFACE, 10)
	var x: float = test.position
	var measured: bool = not test.child.is_empty() and test.stage != "checking"
	if test.child.is_empty():
		var c = ui.view.controls
		if test.selected(c) and c.binding:
			x = c.axes[c.binding.steering]
			measured = true
	var axis := "Centre" if absf(x) < .005 else ("L" if x < 0. else "R") + "  %.1f%%" % (absf(x) * 100.)
	if not measured:
		axis = "—"
	ui.label(at + Vector2(22, 29), "WHEEL POSITION", 13, ui.MUTED, true)
	ui.draw_string(ui.bold, at + Vector2(416, 30), axis, HORIZONTAL_ALIGNMENT_RIGHT, 198, 16, ui.PAPER)
	var rail := at + Vector2(24, 57)
	ui.draw_rect(Rect2(rail, Vector2(588, 5)), ui.RAIL)
	ui.draw_rect(Rect2(rail + Vector2(176, -1), Vector2(236, 7)), Color("38766a"))
	for i in 11:
		var x_tick := roundf(i * 58.8)
		var length := 10. if i in [0, 5, 10] else 5.
		ui.draw_rect(Rect2(rail + Vector2(x_tick - 1, 2 - length), Vector2(2, length * 2)),
			ui.MUTED if i == 5 else Color("617084"))
	var offset := clampf(x / .25, -1., 1.) * 294.
	if measured:
		ui.box(Rect2(rail + Vector2(289 + offset, -10), Vector2(10, 25)),
			ui.AMBER if absf(x) > .25 else ui.PAPER, 4)
	var limit := 800 if test.effect == "spring" else 200
	var ms: int = clampi(test.elapsed, 0, 5000)
	var caption := "Peak request" if test.finished else "Request"
	var request := "%s   %.1f%%  /  %d%%" % [caption, test.level / 100., limit / 100]
	ui.label(at + Vector2(22, 108), "No force commands" if test.effect == "baseline" else request, 15, ui.PAPER, true)
	ui.draw_string(ui.bold, at + Vector2(394, 108), "%.1f s  /  5 s" % (ms / 1000.),
		HORIZONTAL_ALIGNMENT_RIGHT, 220, 16, ui.GREEN if active else ui.PAPER)
	ui.box(Rect2(at + Vector2(24, 126), Vector2(588, 8)), ui.RAIL, 4)
	if ms:
		ui.box(Rect2(at + Vector2(24, 126), Vector2(588. * ms / 5000., 8)), ui.GREEN, 4)
	for t in CUES:
		ui.draw_rect(Rect2(at + Vector2(23 + roundf(588. * t / 5000.), 126), Vector2(2, 8)), ui.SURFACE)
