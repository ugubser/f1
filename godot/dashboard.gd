extends "res://panel.gd"
const SIDE := 266.0
var clean := false
var scrubbing := false
var preview_fraction := 0.0
var dots := {}
var track := PackedVector2Array()
var track_id := ""
var bounds := Rect2()
var labels: Array[Rect2] = []


func camera_area() -> Rect2:
	if clean or view.screens.enlarged:
		return Rect2(Vector2.ZERO, size)
	return Rect2(6, 60, size.x - (SIDE if view.screens.dock else 0.) - 12, size.y - 138)


func handle_press(event: InputEventMouseButton, hit: String) -> bool:
	var screens = view.screens
	var race = view.race
	if hit:
		if hit.begins_with("tile/") and event.button_index == MOUSE_BUTTON_LEFT:
			view.activate(int(hit.get_slice("/", 1)))
			view.act(hit.get_slice("/", 2))
			return true
		return false
	if event.button_index == MOUSE_BUTTON_LEFT:
		var distance := 13.0
		var closest := 0
		for n in dots:
			var d := event.position.distance_to(dots[n])
			if d < distance:
				distance = d
				closest = n
		if closest:
			race.choose(closest)
			return true
	if race.native:
		for i in screens.tiles.size():
			if screens.tiles[i].has_point(event.position):
				if event.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
					view.activate(i)
					if event.double_click:
						view.act("expand")
						return true
				return false
	return true


func draw_dashboard():
	var race = view.race
	var screens = view.screens
	dots.clear()
	draw_rect(Rect2(Vector2.ZERO, size), Color("080d15"))
	if race.native and race.api.loaded:
		for i in screens.tiles.size():
			var rect: Rect2 = screens.tiles[i]
			if not rect.has_area():
				continue
			draw_texture_rect(screens.ports[i].get_texture(), rect, false)
			if not clean:
				draw_tile(i, rect, race, screens)
		if clean or screens.enlarged:
			return
	draw_header(race, screens)
	if not race.api.loaded:
		var text: String = race.api.error if race.api.error else race.api.status
		label(size / 2 - Vector2(230, 8), text, 18, Color.WHITE, true)
		if race.api.live and race.motion.state.has("message"):
			label(size / 2 + Vector2(-230, 22), race.motion.state.message.left(74), 14, MUTED)
		return
	if not race.native or screens.dock:
		var left := size.x - SIDE
		draw_rect(Rect2(left, 62, SIDE - 8, size.y - 142), INK)
		if race.native:
			draw_map(Rect2(left + 17, 77, SIDE - 42, 155), race)
		else:
			draw_map(Rect2(44, 104, left - 96, size.y - 235), race)
		draw_order(left, 243 if race.native else 75, race)
	if race.native and hover.begins_with("layout/") and buttons.has(hover):
		var tip: Vector2 = buttons[hover].position + Vector2(-10, 42)
		box(Rect2(tip, Vector2(80, 30)), PANEL, 6)
		label(
			tip + Vector2(13, 20),
			screens.NAMES[int(hover.get_slice("/", 1))],
			14,
			Color.WHITE,
			true
		)
	draw_playback(race)


func draw_header(race, screens):
	var data: Dictionary = race.motion.state
	var session = data.get("session")
	var title := "Live timing" if race.api.live else "Race replay"
	if session and session.circuit:
		title = (
			session.circuit
			+ "   "
			+ (session.name if race.api.live else str(session.start).left(4))
		)
	draw_rect(Rect2(0, 0, size.x, 54), INK)
	for i in 3:
		var p := Vector2(17 + i * 9, 37)
		draw_colored_polygon(
			[p, p + Vector2(9, -20), p + Vector2(15, -20), p + Vector2(6, 0)],
			RED if i < 2 else Color.WHITE
		)
	button("sessions", Rect2(60, 7, 250, 40))
	label(Vector2(72, 34), title.left(22) + "   ▾", 18, Color.WHITE, true)
	chip("race", Rect2(324, 10, 73, 34), "Tour")
	if race.native:
		for i in screens.NAMES.size():
			var rect := Rect2(430 + i * 47, 8, 43, 38)
			if i == screens.layout:
				box(rect, Color("cb283f"), 7)
			button("layout/%d" % i, rect)
			for tile in screens.rectangles(i, rect.grow_individual(-7, -8, -7, -8)):
				draw_rect(tile.grow(-1), Color.WHITE if i == screens.layout else MUTED)
		chip("dock", Rect2(678, 10, 85, 34), "Map   M", screens.dock)
	elif race.api.loaded:
		var car: Dictionary = race.motion.cars.get(race.target, {})
		var name_text: String = car.get("name", "Timing & track map")
		label(Vector2(428, 33), "2D     /     " + name_text.left(24), 14, MUTED, true)
		var t: Array = race.motion.instruments(race.target, race.time)
		if t and t[1] != null and race.time - t[0] <= data.rendering.staleAfterMs:
			label(Vector2(720, 33), "%d km/h" % t[1], 14, Color.WHITE, true)
	var x := size.x - 454
	draw_circle(Vector2(x, 27), 4, GREEN if data else RED)
	label(
		Vector2(x + 12, 32),
		"Connected" if data else "Offline" if race.api.error else "Connecting",
		14,
		MUTED
	)
	chip(
		"settings",
		Rect2(size.x - 332, 10, 205, 34),
		(
			"%s   ·   %d FPS   ·   v%s"
			% [
				view.PROFILES[view.profile],
				Engine.get_frames_per_second(),
				ProjectSettings.get_setting("application/config/version")
			]
		)
	)
	chip("fullscreen", Rect2(size.x - 117, 10, 58, 34), "F11")
	chip("help", Rect2(size.x - 49, 10, 40, 34), "?")


func draw_tile(i: int, rect: Rect2, race, screens):
	var n: int = race.driver(i)
	var car: Dictionary = race.motion.cars.get(n, {})
	var active: bool = screens.active == i
	var p := rect.position + Vector2(11, 11)
	if active and screens.count() > 1 and not screens.enlarged:
		draw_rect(rect, RED, false, 2)
	var mode: String = "Fixed" if screens.fixed[i] else screens.TITLES[screens.modes[i]]
	if screens.hairpin[i]:
		mode = "Hairpin"
	elif screens.broadcast[i]:
		mode = "Broadcast"
	var badge := Rect2(p, Vector2(181, 32))
	box(badge, PANEL, 7)
	button("tile/%d/camera" % i, badge)
	draw_rect(Rect2(p + Vector2(9, 7), Vector2(4, 18)), Color(car.get("color", "#ffffff")))
	label(p + Vector2(21, 22), car.get("abbreviation", "—") + "  " + str(n), 14, Color.WHITE, true)
	label(p + Vector2(98, 21), mode, 13, MUTED)
	var icon := Rect2(rect.end.x - 44, p.y, 33, 32)
	box(icon, PANEL, 7)
	button("tile/%d/expand" % i, icon)
	var center := icon.get_center()
	for sign_x in [-1, 1]:
		for sign_y in [-1, 1]:
			var corner := center + Vector2(sign_x * 7, sign_y * 6)
			draw_polyline(
				[corner - Vector2(sign_x * 5, 0), corner, corner - Vector2(0, sign_y * 5)],
				Color.WHITE,
				1.6,
				true
			)
	var t: Array = race.motion.instruments(n, race.time)
	var detail := "No position"
	if race.markers.has(n):
		detail = "No telemetry"
		if not t.is_empty():
			detail = (
				("%d km/h" % t[1] if t[1] != null else "— km/h")
				+ ("     G%d" % t[2] if t[2] != null else "     G—")
			)
			if race.time - t[0] > race.motion.state.rendering.staleAfterMs:
				detail = "Stale telemetry"
		if race.stale[n]:
			detail = "Stale position"
	p.y = rect.end.y - 40
	box(Rect2(p, Vector2(144, 29)), PANEL, 7)
	label(p + Vector2(12, 20), detail, 14, Color.WHITE, true)


func draw_map(area: Rect2, race):
	var data: Dictionary = race.motion.state
	var geometry = data.get("geometry")
	if not geometry or geometry.points.size() < 2:
		label(area.get_center() - Vector2(100, 0), "Awaiting a reference lap", 14, MUTED)
		return
	var key: String = data.id + "/" + data.geometryRevision
	if key != track_id:
		track_id = key
		track.clear()
		for row in geometry.points:
			var point := Vector2(row[1], -row[2])
			bounds = Rect2(point, Vector2.ZERO) if track.is_empty() else bounds.expand(point)
			track.append(point)
	var scale_factor := minf(
		area.size.x / maxf(1, bounds.size.x), area.size.y / maxf(1, bounds.size.y)
	)
	var origin := area.get_center() - bounds.get_center() * scale_factor
	draw_set_transform(origin, 0, Vector2.ONE * scale_factor)
	draw_polyline(track, Color("536276"), (4 if race.native else 9) / scale_factor, true)
	draw_polyline(track, Color("d9e3f1"), (1.5 if race.native else 3) / scale_factor, true)
	draw_set_transform(Vector2.ZERO)
	labels.clear()
	for n in race.markers:
		var point: Vector2 = origin + race.markers[n] * Vector2(1, -1) * scale_factor
		if not area.grow(10).has_point(point):
			continue
		dots[n] = point
	if dots.has(race.target):
		draw_dot(race.target, dots[race.target], race, true)
	for n in dots:
		if n != race.target:
			draw_dot(n, dots[n], race, false)
	if dots.has(race.target):
		var point: Vector2 = dots[race.target]
		draw_circle(point, 8 if race.native else 11, Color.WHITE, false, 2, true)


func draw_dot(n: int, point: Vector2, race, selected: bool):
	var car: Dictionary = race.motion.cars[n]
	var r := 4 if race.native else 7
	var tint := MUTED if race.stale[n] else Color(car.color)

	draw_circle(point, r + 1, INK, true, -1, true)
	draw_circle(point, r, tint, true, -1, true)
	if race.native:
		return
	# Prefer the selected label. Move crowded labels to the other side or omit them.
	for offset in [Vector2(11, -10), Vector2(-47, -10), Vector2(-17, -29), Vector2(-17, 10)]:
		var tag := Rect2(point + offset, Vector2(36, 19))
		if tag.end.x > size.x - SIDE - 2 or tag.position.y < 56 or tag.end.y > size.y - 72:
			continue
		if labels.any(func(other): return other.intersects(tag)):
			continue
		if dots.values().any(func(other): return tag.grow(6).has_point(other)):
			continue
		labels.append(tag)
		box(tag, Color("0a101ad9"), 4)
		label(
			tag.position + Vector2(2, 15),
			car.abbreviation,
			14,
			Color.WHITE if selected else MUTED,
			true
		)
		break


func draw_order(x: float, top: float, race):
	label(Vector2(x + 14, top + 14), "POS    DRIVER", 12, MUTED, true)
	label(Vector2(x + 140, top + 14), "TO P1", 12, MUTED, true)
	label(Vector2(x + 210, top + 14), "TYRE", 12, MUTED, true)
	var y := top + 24
	var step := minf(32, (size.y - 86 - y) / maxi(1, race.order.size()))
	for n in race.order:
		var car = race.motion.cars[n]
		var row := Rect2(x + 5, y, SIDE - 18, step)
		if n == race.target:
			box(row, Color("354054"), 4)
		button("driver/%d" % n, row)
		var line := y + step / 2 + 5
		label(
			Vector2(x + 14, line),
			str(int(car.position)) if car.position != null else "—",
			14,
			MUTED
		)
		draw_rect(Rect2(x + 47, y + step / 2 - 7, 4, 14), Color(car.color))
		label(Vector2(x + 60, line), car.abbreviation, 14, Color.WHITE, true)
		var gap = car.timing.leader
		var delta_text := "—"
		if car.timing.status == "leader":
			delta_text = "Leader"
		elif gap:
			delta_text = "+%d L" % gap.value if gap.unit == "laps" else "+%.3f s" % gap.value
		label(Vector2(x + 130, line), delta_text, 13, MUTED)
		var tyre: String = car.tire.compound if car.tire and car.tire.compound else ""
		label(
			Vector2(x + 219, line),
			tyre.left(1) if tyre else "—",
			13,
			Color(race.RUBBER.get(tyre, "8695a5")),
			true
		)
		y += step


func race_time(seconds: float) -> String:
	var t := floori(seconds + 0.00001)
	return "%d:%02d:%02d" % [t / 3600, t / 60 % 60, t % 60]


func draw_playback(race):
	var state: Dictionary = race.motion.state
	var p: Dictionary = state.playback
	var y := size.y - 37
	draw_rect(Rect2(0, y - 33, size.x, 70), INK)
	var lap := "Lap %d" % state.lap if state.lap != null else "Lap —"
	if state.totalLaps != null:
		lap += " / %d" % state.totalLaps
	if race.api.live:
		label(
			Vector2(24, y + 6),
			"LIVE    ·    " + lap + "    ·    " + state.message.left(90),
			16,
			GREEN,
			true
		)
		return
	chip("play", Rect2(16, y - 20, 80, 40), "Pause" if p.playing else "Play", true)
	chip("speed", Rect2(106, y - 20, 65, 40), "%d×" % p.speed)
	var left := 200.0
	var right := size.x - (267 if race.native else 26)
	var fraction := (
		preview_fraction
		if scrubbing
		else clampf((race.time - p.start) / maxf(1, p.end - p.start), 0, 1)
	)
	var duration: float = (p.end - p.start) / 1000.
	label(
		Vector2(left, y - 3),
		lap + "    ·    " + ("Seek" if scrubbing else race.api.status),
		15,
		Color.WHITE,
		true
	)
	label(
		Vector2(right - 151, y - 3),
		race_time(duration * fraction) + "  /  " + race_time(duration),
		14,
		MUTED
	)
	button("seek", Rect2(left, y, right - left, 27))
	var cursor := Vector2(lerpf(left, right, fraction), y + 13)
	draw_line(Vector2(left, y + 13), Vector2(right, y + 13), Color("435064"), 4)
	draw_line(Vector2(left, y + 13), cursor, RED, 4)
	draw_circle(cursor, 7 if hover == "seek" else 5, Color.WHITE, true, -1, true)
	if race.native:
		var overlays: Dictionary = state.settings.overlays
		if overlays.has("estimatedLines"):
			chip(
				"lines",
				Rect2(right + 26, y - 19, 218, 38),
				"Estimated lines    " + ("ON" if overlays.estimatedLines else "OFF")
			)
		else:
			label(Vector2(right + 38, y + 6), "Recorded positions", 15, MUTED)
