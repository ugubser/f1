extends "res://panel.gd"
const SIDE := 266.0
var clean := false
var map_rect: Rect2
var map_origin: Vector2
var map_scale_factor := 1.
var compact: bool:
	get:
		return view.race.native and not view.map_only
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
	if (
		view.placement
		and map_rect.has_point(event.position)
		and event.button_index == MOUSE_BUTTON_LEFT
	):
		var point: Vector2 = (event.position - map_origin) / map_scale_factor * Vector2(1, -1)
		if hit.begins_with("turn/"):
			for c in race.motion.state.geometry.corners:
				if str(c.id) == hit.get_slice("/", 1):
					point = Vector2(c.x, c.y)
		view.place_camera(point, hit.begins_with("turn/"))
		return true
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
	if compact:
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
	if compact and race.api.loaded:
		for i in screens.tiles.size():
			var rect: Rect2 = screens.tiles[i]
			if not rect.has_area():
				continue
			draw_texture_rect(screens.ports[i].get_texture(), rect, false)
			if not clean:
				draw_tile(i, rect, race, screens)
		if not race.shown and not clean:
			var area := camera_area()
			var bar := Rect2(area.get_center() - Vector2(240, 38), Vector2(480, 76))
			box(bar, PANEL)
			label(
				bar.position + Vector2(20, 30),
				"No cars on the surveyed road at this timestamp",
				17,
				Color.WHITE,
				true
			)
			label(
				bar.position + Vector2(20, 55),
				(
					"Waiting for usable positions…"
					if race.api.live
					else "Play or seek forward for recorded positions."
				),
				14,
				MUTED
			)
		if clean or screens.enlarged:
			return
	draw_header(race, screens)
	if not race.api.loaded:
		var text: String = race.api.error if race.api.error else race.api.status
		label(size / 2 - Vector2(230, 8), text, 18, Color.WHITE, true)
		if race.api.live and race.motion.state.has("message"):
			label(size / 2 + Vector2(-230, 22), race.motion.state.message.left(74), 14, MUTED)
		return
	if not compact or screens.dock:
		var left := size.x - (SIDE if compact else 496.)
		draw_rect(Rect2(left, 62, size.x - left - 8, size.y - 142), INK)
		if compact:
			draw_map(Rect2(left + 17, 77, SIDE - 42, 155), race)
		else:
			draw_map(Rect2(66, 161, left - 130, size.y - 371), race)
			draw_map_controls(left, race)
		draw_order(left, 243 if compact else 75, race)
	if compact and hover.begins_with("layout/") and buttons.has(hover):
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
	button("sessions", Rect2(54, 6, 207, 42))
	label(Vector2(63, 34), title.left(18) + "  ▾", 16, Color.WHITE, true)
	chip("race", Rect2(261, 10, 53, 34), "Tour")
	chip("drive", Rect2(322, 10, 60, 34), "Drive")
	if race.api.loaded:
		if race.native:
			chip("map_only", Rect2(390, 10, 55, 34), "Map" if compact else "3D")
			if compact:
				for i in screens.NAMES.size():
					var rect := Rect2(453 + i * 38, 9, 35, 36)
					if i == screens.layout:
						box(rect, Color("cb283f"), 6)
					button("layout/%d" % i, rect)
					for tile in screens.rectangles(i, rect.grow(-6)):
						draw_rect(tile.grow(-1), Color.WHITE)
				chip("dock", Rect2(652, 10, 72, 34), "Tower", screens.dock)
			chip("cameras", Rect2(734, 10, 95, 34), "Cameras")
		chip("notes", Rect2(839, 10, 112, 34), "Notebook")
	var x := size.x - 317.
	chip(
		"settings",
		Rect2(x, 10, 191, 34),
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
	if not screens.instruments[i]:
		return
	var t: Array = race.motion.instruments(n, race.time)
	var detail := "No position"
	if race.markers.has(n) and race.models.has(n) and not race.models[n].visible:
		detail = "Off circuit"
	elif race.markers.has(n):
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
	if (
		t.size() >= 7
		and race.markers.has(n)
		and race.models.has(n)
		and race.models[n].visible
		and not race.stale.get(n, true)
		and race.time - t[0] <= race.motion.state.rendering.staleAfterMs
	):
		var q := p + (Vector2(148, 0) if rect.size.x >= 475 else Vector2(0, -33))
		box(Rect2(q, Vector2(301, 29)), PANEL, 7)
		label(q + Vector2(8, 19), ("%d" % t[3] if t[3] != null else "—") + " rpm", 12, MUTED)
		for j in 2:
			var value = t[4 + j]
			var x := q.x + 89 + j * 78
			label(
				Vector2(x, q.y + 18),
				("TH " if j == 0 else "BR ") + ("%d%%" % value if value != null else "—"),
				11,
				Color.WHITE
			)
			draw_rect(Rect2(x, q.y + 21, 62, 3), Color("354358"))
			if value != null:
				draw_rect(
					Rect2(x, q.y + 21, clampf(value, 0., 100.) * .62, 3), GREEN if j == 0 else RED
				)
		label(
			q + Vector2(246, 19),
			"DRS" if t[6] != null else "DRS —",
			12,
			GREEN if t[6] else MUTED,
			true
		)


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
	map_rect = area.grow(34)
	map_origin = origin
	map_scale_factor = scale_factor
	draw_set_transform(origin, 0, Vector2.ONE * scale_factor)
	draw_polyline(track, Color("536276"), (4 if compact else 9) / scale_factor, true)
	draw_polyline(track, Color("d9e3f1"), (1.5 if compact else 3) / scale_factor, true)
	var overlays: Dictionary = data.settings.overlays
	if overlays.sectors:
		for sector in geometry.sectors:
			var section := PackedVector2Array()
			for row in sector.points:
				section.append(Vector2(row[1], -row[2]))
			if section.size() > 1:
				draw_polyline(
					section, Color(sector.color), (2. if compact else 6.) / scale_factor, true
				)
	draw_set_transform(Vector2.ZERO)
	labels.clear()
	if not compact and overlays.turns:
		for c in geometry.corners:
			var mark := origin + Vector2(c.x, -c.y) * scale_factor
			var id := str(c.id)
			var selected: bool = id == data.settings.selectedTurn
			var rect := Rect2(mark - Vector2(14, 14), Vector2(28, 28))
			for step in range(1, 7):
				if not labels.any(func(other): return other.intersects(rect)):
					break
				rect.position = mark - Vector2(14, 14) + Vector2.RIGHT.rotated(step * 1.1) * 34
			labels.append(rect)
			draw_line(mark, rect.get_center(), MUTED, 1.)
			box(rect, RED if selected else Color("334258"), 12)
			button("turn/" + id, rect)
			draw_string(
				bold, rect.position + Vector2(0, 19), id, HORIZONTAL_ALIGNMENT_CENTER, 28, 12
			)
			if overlays.names and c.get("name"):
				var text := str(c.name).left(25)
				var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 10
				var at := Vector2(
					clampf(rect.position.x, 5., size.x - 500 - w), rect.position.y - 21
				)
				box(Rect2(at, Vector2(w, 20)), PANEL, 4)
				label(at + Vector2(5, 15), text, 12)

	if not compact and race.native:
		for i in view.screens.count():
			var mount: Dictionary = view.screens.mounts[i]
			if not mount or view.screens.modes[i] != "trackside":
				continue
			var center := origin + Vector2(mount.x, -mount.y) * scale_factor
			if not map_rect.has_point(center):
				continue
			var aim: Dictionary = view.screens.aims[i]
			if aim:
				draw_dashed_line(
					center, origin + Vector2(aim.x, -aim.y) * scale_factor, GREEN, 1., 4.
				)
			var tag := Rect2(center - Vector2(14, 11), Vector2(28, 22))
			box(tag, Color("136951"), 5)
			label(tag.position + Vector2(5, 16), "C%d" % (i + 1), 12, Color.WHITE, true)
			labels.append(tag)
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
		draw_circle(point, 8 if compact else 11, Color.WHITE, false, 2, true)


func draw_dot(n: int, point: Vector2, race, selected: bool):
	var car: Dictionary = race.motion.cars[n]
	var r := 4 if compact else 7
	var tint := MUTED if race.stale[n] else Color(car.color)

	draw_circle(point, r + 1, INK, true, -1, true)
	draw_circle(point, r, tint, true, -1, true)
	if compact:
		return
	# Prefer the selected label. Move crowded labels to the other side or omit them.
	for offset in [Vector2(11, -10), Vector2(-47, -10), Vector2(-17, -29), Vector2(-17, 10)]:
		var tag := Rect2(point + offset, Vector2(36, 19))
		if tag.end.x > size.x - 498 or tag.position.y < 56 or tag.end.y > size.y - 72:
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


func draw_map_controls(left: float, race):
	var data: Dictionary = race.motion.state
	var at := 22.
	for k in ["sectors", "turns", "names", "estimatedLines"]:
		if not data.settings.overlays.has(k):
			continue
		var title: String = {
			"turns": "Turns",
			"sectors": "Sectors",
			"names": "Turn names",
			"estimatedLines": "Estimate lines"
		}[k]
		chip("overlay/" + k, Rect2(at, 70, 125, 34), title, data.settings.overlays[k])
		at += 133.
	var info := "Select a numbered turn for details"
	if view.placement:
		info = (
			"Click the map or a turn to place the camera"
			if view.placement == "mount"
			else "Click a point to aim the camera"
		)
	elif data.geometry:
		if data.geometry.corners.is_empty():
			info = "No turn markers supplied"
		for c in data.geometry.corners:
			if str(c.id) == data.settings.selectedTurn:
				info = (
					"Turn %s    ·    %s    ·    Sector %s"
					% [
						c.id,
						c.get("name") if c.get("name") else "Name unavailable",
						str(int(c.sector)) if c.sector else "—"
					]
				)
	label(Vector2(24, size.y - 146), info.left(78), 16, Color.WHITE, true)
	if race.native and data.settings.selectedTurn:
		chip("at_turn", Rect2(left - 183, size.y - 170, 155, 34), "Camera at turn")
	var car = race.motion.cars.get(race.target)
	if car:
		var recorded = car.timing.sampleTime
		var stamp: String = (
			Time.get_time_string_from_unix_time(int(recorded * .001)) + " UTC"
			if recorded != null
			else "No timing sample"
		)
		label(
			Vector2(24, size.y - 108),
			(
				"%s     ·     %s     ·     %s     ·     %s"
				% [car.name, car.teamName, car.timing.status, stamp]
			),
			14,
			MUTED
		)


func gap_text(gap) -> String:
	if not gap:
		return "—"
	return "+%d L" % gap.value if gap.unit == "laps" else "+%.3f s" % gap.value


func draw_order(x: float, top: float, race):
	var headers: Dictionary = (
		{14: "POS", 54: "DRIVER", 128: "TO P1", 206: "TYRE"}
		if compact
		else {14: "POS", 54: "DRIVER", 195: "AHEAD", 277: "TO P1", 365: "TYRE / AGE", 451: "LAP"}
	)
	for column in headers:
		label(Vector2(x + column, top + 14), headers[column], 11, MUTED, true)
	var y := top + 24.
	var step := minf(32, (size.y - 86 - y) / maxi(1, race.order.size()))
	for n in race.order:
		var car = race.motion.cars[n]
		var row := Rect2(x + 5, y, size.x - x - 18, step)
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
		draw_rect(Rect2(x + 42, y + step / 2 - 7, 4, 14), Color(car.color))
		label(
			Vector2(x + 54, line),
			"%s %d" % [car.abbreviation, n],
			13,
			Color.WHITE if race.markers.has(n) else MUTED,
			true
		)
		if car.hasNotification:
			draw_circle(Vector2(x + 114, line - 5), 3, GREEN)
		var lead: bool = car.timing.status == "leader"
		label(
			Vector2(x + (128 if compact else 277), line),
			"Leader" if lead else gap_text(car.timing.leader),
			12,
			MUTED
		)
		var tyre: String = car.tire.compound if car.tire and car.tire.compound else ""
		var age: String = "%d" % car.tire.age if car.tire and car.tire.age != null else "—"
		label(
			Vector2(x + (206 if compact else 365), line),
			(tyre.left(1) if tyre else "—") + "  " + age,
			12,
			Color(race.RUBBER.get(tyre, "8695a5")),
			true
		)
		if not compact:
			label(Vector2(x + 122, line), str(car.teamName).left(10), 11, MUTED)
			label(
				Vector2(x + 195, line), "Leader" if lead else gap_text(car.timing.ahead), 12, MUTED
			)
			label(Vector2(x + 451, line), str(int(car.lap)) if car.lap != null else "—", 13, MUTED)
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
		var statuses := PackedStringArray()
		for value in [state.liveStatus.session, state.liveStatus.track]:
			if value:
				statuses.append(str(value))
		var utc := Time.get_time_string_from_unix_time(
			int((race.time if race.time >= 0 else p.time) / 1000.)
		)
		label(Vector2(18, y + 20), state.message.left(84), 13, MUTED)
		label(
			Vector2(18, y - 4),
			(
				"LIVE    ·    "
				+ lap
				+ "    ·    "
				+ utc
				+ " UTC    ·    "
				+ "   ·   ".join(statuses).left(35)
			),
			15,
			GREEN,
			true
		)
		label(
			Vector2(size.x - 532, y + 5),
			"TV DELAY   %.1f s" % (p.delayMs / 1000.),
			15,
			Color.WHITE,
			true
		)
		for k in 5:
			var d: int = [-5, -1, 1, 5, -300][k]
			chip(
				"delay/%d" % d,
				Rect2(size.x - 365 + k * 70, y - 17, 63, 34),
				"%+d s" % d if k < 4 else "Reset"
			)
		return
	chip("play", Rect2(16, y - 20, 80, 40), "Pause" if p.playing else "Play", true)
	chip("speed", Rect2(106, y - 20, 65, 40), "%d×" % p.speed)
	chip("restart", Rect2(180, y - 20, 48, 40), "↺")
	var left := 247.
	var right := size.x - (267 if compact else 26)
	var fraction := (
		preview_fraction
		if scrubbing
		else clampf((race.time - p.start) / maxf(1, p.end - p.start), 0, 1)
	)
	var duration: float = (p.end - p.start) / 1000.
	label(
		Vector2(left, y - 3),
		(
			lap
			+ "    ·    "
			+ ("Seek" if scrubbing else race.api.status)
			+ "    ·    "
			+ Time.get_time_string_from_unix_time(int(race.time / 1000.))
			+ " UTC"
		),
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
	if compact:
		var overlays: Dictionary = state.settings.overlays
		if overlays.has("estimatedLines"):
			chip(
				"lines",
				Rect2(right + 26, y - 19, 218, 38),
				"Estimated lines    " + ("ON" if overlays.estimatedLines else "OFF")
			)
		else:
			label(Vector2(right + 38, y + 6), "Recorded positions", 15, MUTED)
