extends "res://panel.gd"
## A single low transport strip leaves the road and vanishing point visible.
const Takes = preload("res://benchmark/takes.gd")
const NAMES := ["Dry", "Rain", "Banking", "Fairmont", "Tunnel", "Bridge", "Pits"]
const ICE := Color("80e2fc")
const STRIP := Color("08101cf4")
const RAIL := Color("415065")
const SLOT := Color("1b283a")
var drag := false


func keycap(key: String, rect: Rect2, text: String, lit := false, accent := ICE):
	box(rect, accent if lit else SLOT, 6)
	var base := Vector2(0., rect.size.y * .5 + 5.)
	draw_string(
		bold,
		rect.position + base,
		text,
		HORIZONTAL_ALIGNMENT_CENTER,
		rect.size.x,
		14,
		INK if lit else Color.WHITE
	)
	button(key, rect)


func _draw():
	buttons.clear()
	if not view or not view.shot:
		return
	var shot: Takes = view.shot
	var w := 1108.
	var x := roundf((size.x - w) * .5)
	var y := size.y - 145.
	box(Rect2(x, y, w, 124), STRIP, 16)
	var accent := ICE if view.proposed else Color("ffd293")
	var venue: String = view.viewer.venue.title
	label(
		Vector2(x + 22., y + 27.),
		venue + "    /    " + shot.spec.light.to_upper(),
		13,
		accent,
		true
	)
	label(Vector2(x + 22., y + 57.), shot.spec.title, 24, Color.WHITE, true)
	keycap("play", Rect2(x + 22., y + 74., 82., 32.), "Pause" if view.playing else "Play")
	keycap("still", Rect2(x + 112., y + 74., 108., 32.), "F   Key frame")
	x += 244.
	for i in NAMES.size():
		keycap(
			"shot/%d" % i,
			Rect2(x + 91. * i, y + 16., 84., 30.),
			"%d  %s" % [i + 1, NAMES[i]],
			i == view.index,
			accent
		)
	var left := Vector2(x, y + 68.)
	var right := left + Vector2(536., 0.)
	var cursor := left.lerp(right, inverse_lerp(shot.start, shot.end, view.time))
	var mark := left.lerp(right, inverse_lerp(shot.start, shot.end, shot.spec.still))
	draw_line(left, right, RAIL, 4., true)
	draw_line(left, cursor, accent, 4., true)
	draw_line(mark - Vector2(0., 6.), mark + Vector2(0., 6.), Color.WHITE, 2.)
	draw_circle(cursor, 6., accent, true, -1., true)
	button("seek", Rect2(left.x, left.y - 12., 536., 24.))
	var clock := "%d:%05.2f" % [int(view.time / 60.), fposmod(view.time, 60.)]
	label(right + Vector2(17., 5.), clock, 16, Color.WHITE, true)
	label(
		Vector2(x, y + 102.),
		"Space  Play / pause      ← →  Step      Tab  Compare      C  Camera      H  Hide      Esc  Exit",
		14,
		MUTED
	)
	x += 651.
	keycap("before", Rect2(x, y + 16., 89., 30.), "A   Current", not view.proposed, accent)
	keycap("after", Rect2(x + 96., y + 16., 89., 30.), "B   Trial", view.proposed, accent)
	keycap("camera", Rect2(x, y + 53., 185., 26.), Takes.VIEWS[view.angle] + "   /   1×")
	keycap(
		"quality",
		Rect2(x, y + 86., 185., 24.),
		"G   " + ("High" if view.quality == 3 else "Balanced")
	)


func _input(event: InputEvent):
	if not visible:
		drag = false
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		drag = false
		if event.pressed:
			var action := hit_test(event.position)
			if action == "seek":
				view.playing = false
				drag = true
			elif action:
				view.act(action)
	elif event is InputEventMouseMotion:
		var hit := hit_test(event.position)
		if hit != hover:
			hover = hit
			queue_redraw()
	else:
		return
	if drag:
		var bar: Rect2 = buttons.seek
		var t := inverse_lerp(bar.position.x, bar.end.x, event.position.x)
		view.seek(lerpf(view.shot.start, view.shot.end, t))
