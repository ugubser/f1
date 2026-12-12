extends Control
## Draw in viewport units so the interface stays sharp as 3D resolution changes.
const RED := Color("ff394b")
const MUTED := Color("bbc5d4")
const PANEL := Color("0c111bf5")
const ROWS := [
	["B   /   C", "Race or tour, cycle race camera"],
	["1 – 6   /   ←  →", "Viewpoints, previous or next driver"],
	["F", "Jump to Fairmont at 0:44.5"],
	["J   /   K   /   L", "Seek ±5 s, toggle estimated lines"],
	["Drag", "Orbit the focus point"],
	["Shift + drag", "Pan the camera"],
	["Scroll or pinch", "Move closer or farther"],
	["W A S D   /   Q E", "Fly and descend or rise"],
	["Shift", "Fly faster"],
	["Space   /   T", "Play or pause, change speed"],
	["R   /   H", "Reset viewpoint, hide controls"],
	["G   /   Esc", "Change quality, close this guide"],
]
var view
var help_open := false
var buttons := {}
var hover := ""
var scrubbing := false
var preview_fraction := 0.0
var resume := false
var course := PackedVector2Array()
var font := ThemeDB.fallback_font
var bold := FontVariation.new()
var refresh := 0.0
var button_down := false


func setup(viewer):
	view = viewer
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	bold.base_font = font
	bold.variation_embolden = 0.68
	for i in range(0, view.path.size(), 9):
		course.append(map_point(view.path[i]))
	course.append(course[0])


func map_point(point: Vector3) -> Vector2:
	return (Vector2(point.x, point.z) - Vector2(-113, 294)).rotated(1.04) * 0.082


func _process(delta):
	refresh += delta
	if refresh > 0.5:
		refresh = 0.0
		queue_redraw()


func box(rect: Rect2, tint: Color, rounding := 12):
	var style := StyleBoxFlat.new()
	style.bg_color = tint
	style.set_corner_radius_all(rounding)
	if tint == PANEL:
		style.shadow_size = 8
		style.shadow_color = Color(0, 0, 0, 0.24)
		style.set_border_width_all(1)
		style.border_color = Color(1, 1, 1, 0.14)
	draw_style_box(style, rect)


func label(at: Vector2, value: String, height := 15, tint := Color.WHITE, strong := false):
	draw_string(bold if strong else font, at, value, HORIZONTAL_ALIGNMENT_LEFT, -1, height, tint)


func button(action: String, rect: Rect2):
	buttons[action] = rect
	if hover == action and action != "seek":
		box(rect, Color(1, 1, 1, 0.13), 8)


func time_text(offset: float) -> String:
	var elapsed := floori(offset / view.TOUR_RATE)
	return "%d:%02d" % [elapsed / 60, elapsed % 60]


func _draw():
	if not view:
		return
	buttons.clear()
	var w := size.x
	box(Rect2(28, 26, 230, 58), PANEL)
	for i in 3:
		var p := Vector2(43 + i * 11, 67)
		draw_colored_polygon(
			[p, p + Vector2(11, -24), p + Vector2(19, -24), p + Vector2(8, 0)],
			RED if i < 2 else Color.WHITE
		)
	label(Vector2(99, 63), "MONACO", 22, Color.WHITE, true)
	label(Vector2(210, 62), "’24", 17, MUTED)
	box(Rect2(w - 260, 26, 232, 48), PANEL)
	button("quality", Rect2(w - 255, 31, 173, 38))
	label(Vector2(w - 240, 56), view.PROFILES[view.profile], 15, Color.WHITE, true)
	label(Vector2(w - 157, 56), "%d FPS" % Engine.get_frames_per_second(), 14, MUTED)
	draw_line(Vector2(w - 78, 39), Vector2(w - 78, 61), Color("47505f"))
	button("help", Rect2(w - 72, 31, 38, 38))
	draw_circle(Vector2(w - 53, 50), 11, Color.WHITE, false, 1.4, true)
	label(Vector2(w - 57, 55), "?", 14, Color.WHITE, true)
	var race = view.race
	var replay: bool = race.api.active
	var loaded: bool = race.api.loaded
	var state: Dictionary = race.motion.state
	box(Rect2(269, 26, 157, 58), PANEL)
	button("race", Rect2(274, 31, 147, 48))
	draw_circle(Vector2(294, 55), 5, RED, true, -1, true)
	label(Vector2(310, 61), "Back to tour" if replay else "Race replay", 16, Color.WHITE, true)
	if loaded:
		race_status(race)
	elif replay:
		box(Rect2(28, 95, 565 if race.api.error else 230, 46), PANEL)
		label(Vector2(45, 124), race.api.error if race.api.error else race.api.status, 15)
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
	var title: String = view.presets[view.preset][0].substr(4)
	var eyebrow := "VIEWPOINT    %02d / 06" % (view.preset + 1)
	if view.touring:
		title = view.tour_location()
		eyebrow = "TOUR    " + ("PLAYING" if view.playing else "PAUSED")
	elif view.free:
		title = "Free camera"
		eyebrow = "R    RESET VIEW"
	if replay:
		var car: Dictionary = race.motion.cars.get(race.target, {})
		eyebrow = (
			"C    " + race.TITLES[race.mode()].to_upper() if race.following else "C    FOLLOW CAR"
		)
		title = "%s   #%d" % [car.abbreviation, race.target] if car else "No target"
		button("camera", Rect2(start + 53, y - 32, 173, 64))
	label(Vector2(start + 61, y - 7), eyebrow, 12, MUTED, true)
	label(Vector2(start + 60, y + 19), title, 21, Color.WHITE, true)
	draw_line(Vector2(start + 282, y - 22), Vector2(start + 282, y + 22), Color("47505f"))
	var play := Vector2(start + 330, y)
	button("play", Rect2(play - Vector2(23, 23), Vector2(46, 46)))
	draw_circle(play, 23, RED, true, -1, true)
	if view.playing or (loaded and state.playback.playing):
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
	if replay:
		fraction = 0
		clock = ""
		caption = race.api.status
		rate = "–"
		if loaded:
			var p: Dictionary = state.playback
			fraction = (
				preview_fraction
				if scrubbing
				else clampf((race.time - p.start) / (p.end - p.start), 0, 1)
			)
			var duration: float = (p.end - p.start) / 1000.0
			clock = race_time(duration * fraction) + "  /  " + race_time(duration)
			caption = (
				"Lap %d / %d   ·   %s"
				% [state.lap, state.totalLaps, "Seek" if scrubbing else race.api.status]
			)
			rate = str(int(p.speed))
	label(Vector2(left, y - 3), caption, 16, Color.WHITE, true)
	label(Vector2(right - (145 if replay else 91), y - 3), clock, 14, MUTED)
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
	if replay:
		for n in race.markers:
			if n != race.target:
				draw_circle(
					map_point(race.markers[n]),
					2.5,
					Color(race.motion.cars[n].color),
					true,
					-1,
					true
				)
		if race.markers.has(race.target):
			marker = map_point(race.markers[race.target])
		else:
			marker = Vector2.INF
	if marker.length() < 52:
		draw_circle(marker, 5.5, Color.WHITE, true, -1, true)
		draw_circle(marker, 4, RED, true, -1, true)
	draw_set_transform(Vector2.ZERO)
	if help_open:
		var p := Vector2(w - 466, 86)
		box(Rect2(p, Vector2(438, 507)), PANEL, 14)
		label(p + Vector2(24, 38), "Camera controls", 20, Color.WHITE, true)
		for i in ROWS.size():
			label(p + Vector2(24, 78 + i * 33), ROWS[i][0], 15, Color.WHITE, true)
			label(p + Vector2(164, 78 + i * 33), ROWS[i][1], 15, MUTED)

		label(p + Vector2(24, 486), "OpenF1   ·   Map © OpenStreetMap contributors", 13, MUTED)


func race_time(seconds: float) -> String:
	var t := floori(seconds + 0.00001)
	return "%d:%02d:%02d" % [t / 3600, t / 60 % 60, t % 60]


func race_status(race):
	var state: Dictionary = race.motion.state
	var car: Dictionary = race.motion.cars.get(race.target, {})
	var color := Color(car.get("color", "#a1aabc"))
	box(Rect2(28, 95, 230, 111), PANEL)
	draw_rect(Rect2(44, 113, 4, 27), color)
	var place: String = "P%d" % car.position if car.get("position") != null else "—"
	label(Vector2(58, 134), place + "   " + car.get("abbreviation", "—"), 19, Color.WHITE, true)
	label(Vector2(172, 132), "%d / %d" % [race.shown, race.order.size()], 14, MUTED)
	var rows: Array = race.instruments
	var detail := "No current position"
	if race.markers.has(race.target):
		detail = "Telemetry unavailable"
		if not rows.is_empty():
			var speed: String = "%d km/h" % rows[1] if rows[1] != null else "— km/h"
			var gear: String = "Gear %d" % rows[2] if rows[2] != null else "Gear —"
			detail = speed + "     " + gear
			if race.time - rows[0] > state.rendering.staleAfterMs:
				detail = "Stale telemetry"
	label(Vector2(45, 164), "Stale position" if race.stale else detail, 15)
	if state.settings.overlays.has("estimatedLines"):
		button("lines", Rect2(36, 171, 213, 29))
		label(
			Vector2(45, 191),
			"L   Estimated lines  " + ("ON" if state.settings.overlays.estimatedLines else "OFF"),
			13,
			MUTED,
			true
		)
	else:
		label(Vector2(45, 191), "Recorded positions", 13, MUTED)


func scrub(x: float):
	var bar: Rect2 = buttons.seek
	preview_fraction = clampf((x - bar.position.x) / bar.size.x, 0, 1)
	queue_redraw()
	if not view.race.api.active:
		view.seek(preview_fraction * (view.path.size() - 1))


func _input(event):
	if not visible or not (event is InputEventMouseMotion or event is InputEventMouseButton):
		return
	if button_down:
		if event is InputEventMouseButton and not event.pressed:
			button_down = false
		get_viewport().set_input_as_handled()
		return
	var hit := ""
	for key in buttons:
		if buttons[key].has_point(event.position):
			hit = key
			break
	if hit != hover:
		hover = hit
		queue_redraw()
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
