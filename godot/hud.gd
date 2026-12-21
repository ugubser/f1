extends "res://dashboard.gd"
const ROWS := [
	["B   /   F3", "Race replay, drive at Monza"],
	["C   /   Shift+C   /   U", "Camera, TV pod, broadcast"],
	["1 – 9   /   I", "Viewpoints, cycle scenery"],
	["0   /   F   /   Y", "Ferrari close-up, overview, hairpin pan"],
	["J   /   K   /   L", "Seek ±5 s, toggle estimated lines"],
	["Drag", "Orbit the focus point"],
	["Shift + drag", "Pan the camera"],
	["Scroll or pinch", "Move closer or farther"],
	["W A S D   /   Q E", "Fly and descend or rise"],
	["V   /   Tab", "Change layout, select camera"],
	["X   /   M", "Expand pane, toggle map"],
	["O   /   P", "Sessions, settings and profile"],
	["F11   /   N", "Full screen, scenery motion"],
	["Space   /   T", "Play or pause, change speed"],
	["R   /   H", "Reset viewpoint, hide controls"],
	["G   /   Esc", "Change quality, close this guide"],
]
var help_open := false
var resume := false
var map_center: Vector2
var map_scale: float
var course := PackedVector2Array()
var menu := preload("res://sessions.gd").new()
var refresh := 0.0
var button_down := false


func setup(viewer):
	super.setup(viewer)
	add_child(menu)
	menu.setup(viewer)
	rebuild_course()


func rebuild_course():
	course.clear()
	var bounds := Rect2(Vector2(view.path[0].x, view.path[0].z), Vector2.ZERO)
	for point in view.path:
		bounds = bounds.expand(Vector2(point.x, point.z))
	map_center = bounds.get_center()
	map_scale = 74. / maxf(bounds.size.x, bounds.size.y)
	for i in range(0, view.path.size(), 9):
		course.append(map_point(view.path[i]))
	course.append(course[0])


func map_point(point: Vector3) -> Vector2:
	if view.race.circuit != view.race.MONACO:
		return (Vector2(point.x, point.z) - map_center) * map_scale
	return (Vector2(point.x, point.z) - Vector2(-113, 294)).rotated(1.04) * 0.082


func _process(delta):
	refresh += delta
	if refresh > 0.5:
		refresh = 0.0
		queue_redraw()


func time_text(offset: float) -> String:
	var elapsed := floori(offset / view.TOUR_RATE)
	return "%d:%02d" % [elapsed / 60, elapsed % 60]


func _draw():
	if not view:
		return
	buttons.clear()
	if view.race.api.active:
		draw_dashboard()
	else:
		draw_tour()
	if help_open:
		draw_help()


func draw_tour():
	var w := size.x
	box(Rect2(28, 26, 230, 58), PANEL)
	for i in 3:
		var p := Vector2(43 + i * 11, 67)
		draw_colored_polygon(
			[p, p + Vector2(11, -24), p + Vector2(19, -24), p + Vector2(8, 0)],
			RED if i < 2 else Color.WHITE
		)
	button("venue", Rect2(28, 26, 230, 58))
	label(
		Vector2(97, 63),
		view.venue.title,
		14 if view.venue.title.length() > 10 else 17,
		Color.WHITE,
		true
	)
	label(Vector2(215, 62), "⇄ Z", 15, MUTED)
	box(Rect2(w - 260, 26, 232, 48), PANEL)
	button("quality", Rect2(w - 255, 31, 173, 38))
	label(Vector2(w - 240, 56), view.PROFILES[view.profile], 15, Color.WHITE, true)
	label(Vector2(w - 157, 56), "%d FPS" % Engine.get_frames_per_second(), 14, MUTED)
	draw_line(Vector2(w - 78, 39), Vector2(w - 78, 61), Color("47505f"))
	button("help", Rect2(w - 72, 31, 38, 38))
	draw_circle(Vector2(w - 53, 50), 11, Color.WHITE, false, 1.4, true)
	label(Vector2(w - 57, 55), "?", 14, Color.WHITE, true)
	chip("race", Rect2(270, 31, 134, 46), "Race replay", true)
	chip("drive", Rect2(414, 31, 124, 46), "Drive   F3")
	chip("sessions", Rect2(548, 31, 126, 46), "Sessions   ▾")
	chip(
		"settings",
		Rect2(684, 31, 164, 46),
		"Settings   v" + ProjectSettings.get_setting("application/config/version")
	)
	chip("details", Rect2(858, 31, 122, 46), "Scenery   I")
	var length := minf(w - 56, 1000)
	var start := (w - length) / 2
	var y := size.y - 72
	var end := start + length
	box(Rect2(start, y - 42, length, 84), PANEL, 18)
	for direction in [-1, 1]:
		var center := Vector2(start + (32 if direction < 0 else 248), y)
		button(
			"prev" if direction < 0 else "next", Rect2(center - Vector2(20, 23), Vector2(40, 46))
		)
		var tip := center + Vector2(direction * 3, 0)
		draw_polyline(
			[tip + Vector2(-direction * 7, -7), tip, tip + Vector2(-direction * 7, 7)],
			Color.WHITE,
			2,
			true
		)
	var title: String = view.presets[view.preset].title
	var eyebrow := "VIEWPOINT    %02d / %02d" % [view.preset + 1, view.presets.size()]
	if view.touring:
		title = view.tour_location()
		eyebrow = "TOUR    " + ("PLAYING" if view.playing else "PAUSED")
	elif view.free:
		title = "Free camera"
		eyebrow = "R    RESET VIEW"
	label(Vector2(start + 61, y - 7), eyebrow, 12, MUTED, true)
	label(Vector2(start + 60, y + 19), title, 21, Color.WHITE, true)
	draw_line(Vector2(start + 282, y - 22), Vector2(start + 282, y + 22), Color("47505f"))
	var play := Vector2(start + 330, y)
	button("play", Rect2(play - Vector2(23, 23), Vector2(46, 46)))
	draw_circle(play, 23, RED, true, -1, true)
	if view.playing:
		for x in [-6, 2]:
			draw_rect(Rect2(play + Vector2(x, -8), Vector2(4, 16)), Color.WHITE)
	else:
		draw_colored_polygon(
			[play + Vector2(-5, -9), play + Vector2(9, 0), play + Vector2(-5, 9)], Color.WHITE
		)
	var left := start + 375
	var right := end - 206
	var fraction: float = view.distance / view.path.size()
	var clock: String = time_text(view.distance) + "  /  " + time_text(view.path.size())
	var caption := "Circuit tour"
	var rate: String = str(view.SPEEDS[view.speed]).trim_suffix(".0")
	label(Vector2(left, y - 3), caption, 16, Color.WHITE, true)
	label(Vector2(right - 91, y - 3), clock, 14, MUTED)
	button("seek", Rect2(left, y + 2, right - left, 28))
	var a := Vector2(left, y + 15)
	var b := Vector2(right, y + 15)
	var cursor := a.lerp(b, fraction)
	draw_line(a, b, Color("515c70"), 4, true)
	draw_line(a, cursor, RED, 4, true)
	draw_circle(cursor, 7 if hover == "seek" else 5, Color.WHITE, true, -1, true)
	var speed_box := Rect2(right + 21, y - 18, 59, 36)
	box(speed_box, Color("252e3b"), 8)
	button("speed", speed_box)
	label(
		Vector2(right + (31 if rate.length() > 1 else 40), y + 6), rate + "×", 15, Color.WHITE, true
	)
	draw_set_transform(Vector2(end - 61, y))
	draw_polyline(course, Color("d4dce8"), 2.0, true)
	var marker := map_point(view.point_at(view.distance) if view.touring else view.camera.position)
	if marker.length() < 52:
		draw_circle(marker, 5.5, Color.WHITE, true, -1, true)
		draw_circle(marker, 4, RED, true, -1, true)
	draw_set_transform(Vector2.ZERO)


func draw_help():
	var p := Vector2(size.x - 486, 86)
	box(Rect2(p, Vector2(458, 606)), PANEL, 14)
	label(p + Vector2(24, 38), "Camera controls", 20, Color.WHITE, true)
	for i in ROWS.size():
		var row: Array = ROWS[i]
		if i == 3 and (view.race.circuit != view.race.MONACO or not view.race.api.active):
			row = ["Z", "Switch circuit in offline tour"]
		label(p + Vector2(24, 78 + i * 31), row[0], 15, Color.WHITE, true)
		label(p + Vector2(164, 78 + i * 31), row[1], 15, MUTED)
	label(p + Vector2(24, 585), "OpenF1   ·   Map © OpenStreetMap contributors", 13, MUTED)


func scrub(x: float):
	var bar: Rect2 = buttons.seek
	preview_fraction = clampf((x - bar.position.x) / bar.size.x, 0, 1)
	queue_redraw()
	if not view.race.api.active:
		view.seek(preview_fraction * (view.path.size() - 1))


func _input(event):
	if (
		not visible
		or menu.visible
		or not (event is InputEventMouseMotion or event is InputEventMouseButton)
	):
		return
	if button_down:
		if event is InputEventMouseButton and not event.pressed:
			button_down = false
		get_viewport().set_input_as_handled()
		return
	var hit := hit_test(event.position)
	if view.race.api.active and not scrubbing:
		if event is InputEventMouseButton and event.pressed:
			if handle_press(event, hit):
				get_viewport().set_input_as_handled()
				return
	if hit != hover:
		hover = hit
		queue_redraw()
	if scrubbing and not buttons.has("seek"):
		scrubbing = false
	if scrubbing:
		scrub(event.position.x)
		if (
			event is InputEventMouseButton
			and event.button_index == MOUSE_BUTTON_LEFT
			and not event.pressed
		):
			scrubbing = false
			if view.race.api.active:
				view.race.seek(preview_fraction)
			else:
				view.playing = resume
		get_viewport().set_input_as_handled()
	elif (
		hit
		and event is InputEventMouseButton
		and event.button_index == MOUSE_BUTTON_LEFT
		and event.pressed
	):
		if hit == "seek":
			resume = view.playing
			view.playing = false
			scrubbing = true
			scrub(event.position.x)
		else:
			button_down = true
			view.act(hit)
		get_viewport().set_input_as_handled()
