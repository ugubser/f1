extends "res://panel.gd"
## Secondary panels share the current API view, including on a delayed live stream.
const KINDS := {"control": "Race control", "pit": "Pit stops", "radio": "Team radio"}
const COLORS := {"control": Color("e8bb5a"), "pit": Color("6cafed"), "radio": Color("69e2b9")}
var first_event := 0


func clock_text(t: float) -> String:
	return Time.get_time_string_from_unix_time(int(t * .001))


func notebook(at: Vector2):
	var race = view.race
	var state: Dictionary = race.motion.state
	var selected = state.settings.selectedDriver
	var car: Dictionary = race.motion.cars.get(int(selected) if selected != null else 0, {})
	var caption := "Whole field   ·   Track-wide messages included"
	if car:
		var tire = car.get("tire")
		caption = (
			"%s   ·   %s   ·   %s"
			% [
				car.name,
				car.teamName,
				(
					(
						"%s, %s laps"
						% [tire.compound, str(int(tire.age)) if tire.age != null else "—"]
					)
					if tire
					else "Tyres unavailable"
				)
			]
		)
	label(at + Vector2(28, 84), caption, 16, Color.WHITE, true)
	chip("all", Rect2(at + Vector2(745, 58), Vector2(162, 34)), "All drivers", selected == null)
	for i in 3:
		var kind: String = KINDS.keys()[i]
		chip(
			"filter/" + kind,
			Rect2(at + Vector2(28 + 155 * i, 103), Vector2(146, 34)),
			KINDS[kind],
			kind in state.settings.notifications
		)
	var events: Array = state.events.items
	first_event = clampi(first_event, 0, maxi(0, events.size() - 1))
	var last := mini(events.size(), first_event + 7)
	label(
		at + Vector2(521, 126),
		"%d – %d  /  %d events" % [first_event + 1 if last else 0, last, state.events.total],
		14,
		MUTED
	)
	if first_event:
		chip("recent", Rect2(at + Vector2(718, 103), Vector2(90, 34)), "Newer")
	if last < events.size():
		chip("older", Rect2(at + Vector2(817, 103), Vector2(90, 34)), "Older")
	for i in range(first_event, last):
		var item: Dictionary = events[i]
		var p := at + Vector2(28, 150 + 62 * (i - first_event))
		box(Rect2(p, Vector2(879, 57)), INK, 6)
		var tint: Color = COLORS.get(item.kind, MUTED)
		draw_rect(Rect2(p, Vector2(3, 57)), tint)
		if not race.api.live:
			chip(
				"stamp/%d" % item.time,
				Rect2(p + Vector2(12, 11), Vector2(94, 34)),
				clock_text(item.time)
			)
		else:
			label(p + Vector2(17, 34), clock_text(item.time), 14, MUTED)
		var names := PackedStringArray()
		for n in item.drivers:
			names.append(race.motion.cars.get(int(n), {}).get("abbreviation", str(int(n))))
		var tag: String = (
			KINDS.get(item.kind, item.kind).to_upper()
			+ "   /   "
			+ (" · ".join(names) if names else "TRACK")
		)
		if item.get("lap"):
			tag += "   /   LAP %d" % item.lap
		label(p + Vector2(120, 19), tag.left(76), 12, tint, true)
		draw_string(
			font,
			p + Vector2(120, 42),
			str(item.message).replace("\n", " "),
			HORIZONTAL_ALIGNMENT_LEFT,
			640 if item.kind == "radio" else 744,
			14
		)
		if item.kind == "radio":
			if item.get("clipId"):
				chip("clip/" + item.clipId, Rect2(p + Vector2(770, 11), Vector2(97, 34)), "Listen")
			else:
				label(p + Vector2(777, 33), "No audio", 13, MUTED)
	if not events.size():
		label(
			at + Vector2(30, 192),
			"No messages in these categories at the displayed time.",
			16,
			MUTED
		)
	var sources := PackedStringArray()
	for key in ["race_control", "pit", "team_radio"]:
		if state.availability.has(key):
			sources.append(
				key.replace("_", " ").capitalize() + "   " + str(state.availability[key].status)
			)
	label(
		at + Vector2(30, 607),
		(
			"     ·     ".join(sources)
			if sources
			else "Live session   ·   Availability follows the timing feed"
		),
		13,
		MUTED
	)
	var clip = state.radio
	var radio = race.api.radio
	if clip:
		box(Rect2(at + Vector2(28, 628), Vector2(879, 79)), INK)
		label(
			at + Vector2(42, 657),
			(
				"Radio unavailable"
				if radio.failed
				else "Team radio    /    " + clock_text(clip.eventTime) + " UTC"
			),
			14,
			GREEN,
			true
		)
		var duration: float = radio.stream.get_length() if radio.stream else 0.
		var elapsed: float = radio.get_playback_position()
		label(
			at + Vector2(42, 684),
			(
				"%.1f  /  %.1f s" % [elapsed, duration]
				if duration
				else ("Retry the clip" if radio.failed else "Loading…")
			),
			13,
			MUTED
		)
		if duration:
			var bar := Rect2(at + Vector2(304, 649), Vector2(342, 36))
			button("audio_seek", bar)
			var p := bar.position + Vector2(0, 18)
			draw_line(p, p + Vector2(342, 0), MUTED, 4)
			draw_circle(p + Vector2(clampf(elapsed / duration, 0., 1.) * 342, 0), 6, GREEN)
		chip(
			"audio_toggle",
			Rect2(at + Vector2(675, 649), Vector2(98, 36)),
			"Retry" if radio.failed else ("Pause" if clip.playing else "Play")
		)
		chip("audio_stop", Rect2(at + Vector2(784, 649), Vector2(103, 36)), "Stop")
	else:
		label(
			at + Vector2(30, 662),
			(
				"Times in UTC   ·   "
				+ (
					"Replay timestamps pause at the event."
					if not race.api.live
					else "Live timing follows your TV delay."
				)
			),
			14,
			MUTED
		)
		if state.events.total > events.size():
			label(
				at + Vector2(30, 690),
				(
					"Latest %d messages shown. Select a driver or category to narrow the list."
					% events.size()
				),
				14,
				MUTED
			)


func notebook_action(hit: String, point: Vector2):
	var api = view.race.api
	if not api.loaded or api.busy:
		return
	var state: Dictionary = api.motion.state
	var value := hit.get_slice("/", 1)
	match hit.get_slice("/", 0):
		"all":
			first_event = 0
			api.command({"selectedDriver": null}, true)
		"filter":
			first_event = 0
			var kinds: Array = state.settings.notifications.duplicate()
			if value in kinds:
				kinds.erase(value)
			else:
				kinds.append(value)
			api.command({"notifications": kinds}, true)
		"older":
			first_event += 7
		"recent":
			first_event = maxi(0, first_event - 7)
		"stamp":
			if not api.live:
				first_event = 0
				api.command(
					{
						"action": "seek",
						"time":
						clampi(int(value), int(state.playback.start), int(state.playback.end))
					}
				)
		"clip":
			api.radio.control("play", value)
		"audio_stop":
			api.radio.control("stop")
		"audio_toggle":
			if state.radio:
				if api.radio.failed:
					api.radio.control("play", state.radio.clipId)
				else:
					api.radio.control("pause" if state.radio.playing else "play")
		"audio_seek":
			if api.radio.stream:
				var bar: Rect2 = buttons.audio_seek
				api.radio.control(
					"seek",
					"",
					(
						api.radio.stream.get_length()
						* clampf((point.x - bar.position.x) / bar.size.x, 0., 1.)
					)
				)


func cameras(at: Vector2):
	var s = view.screens
	var i: int = s.active
	for j in s.count():
		var n: int = view.race.driver(j)
		chip(
			"pane/%d" % j,
			Rect2(at + Vector2(28 + j * 213, 71), Vector2(201, 39)),
			(
				"Pane %d   /   %s"
				% [j + 1, view.race.motion.cars.get(n, {}).get("abbreviation", "Leader")]
			),
			j == i
		)
	for j in s.TITLES.size():
		var name: String = s.TITLES.keys()[j]
		chip(
			"mode/" + name,
			Rect2(at + Vector2(28 + 122 * j, 132), Vector2(114, 38)),
			s.TITLES[name],
			not s.fixed[i] and ("director" if s.broadcast[i] else s.modes[i]) == name
		)
	var labels := ["Field of view    %d°" % s.fov(i), "Mount height    %.1f m" % s.heights[i]]
	for j in 2:
		var p := at + Vector2(28 + 303 * j, 191)
		label(p + Vector2(0, 23), labels[j], 14, MUTED, true)
		for k in 2:
			chip(
				("lens/" if j == 0 else "height/") + str(k * 2 - 1),
				Rect2(p + Vector2(177 + 47 * k, 0), Vector2(41, 34)),
				"+" if k else "−"
			)
	chip(
		"telemetry",
		Rect2(at + Vector2(665, 191), Vector2(204, 34)),
		"Telemetry  " + ("ON" if s.instruments[i] else "OFF"),
		s.instruments[i]
	)
	chip("mount", Rect2(at + Vector2(28, 249), Vector2(205, 37)), "Place on map")
	if s.mounts[i]:
		chip("aim", Rect2(at + Vector2(246, 249), Vector2(184, 37)), "Aim on map")
		chip(
			"follow",
			Rect2(at + Vector2(442, 249), Vector2(188, 37)),
			"Follow driver",
			not s.aims[i]
		)
	if (
		s.modes[i] == "orbit"
		and not s.fixed[i]
		and not s.broadcast[i]
		and view.race.markers.has(view.race.driver(i))
	):
		chip("pin", Rect2(at + Vector2(644, 249), Vector2(225, 37)), "Pin this orbit view")
	label(at + Vector2(28, 326), "ASSIGN DRIVER", 13, MUTED, true)
	for j in view.race.order.size():
		var n: int = view.race.order[j]
		var car: Dictionary = view.race.motion.cars[n]
		var p := at + Vector2(28 + j % 8 * 110, 341 + floori(j / 8.) * 43)
		chip(
			"assign/%d" % n,
			Rect2(p, Vector2(102, 36)),
			"%s   %d" % [car.abbreviation, n],
			s.drivers[i] == n
		)
		draw_rect(Rect2(p + Vector2(3, 7), Vector2(3, 22)), Color(car.color))
	label(at + Vector2(28, 512), "TRACKSIDE   /   PLACE AT TURN", 13, MUTED, true)
	var geometry = view.race.motion.state.geometry
	if geometry:
		for j in mini(geometry.corners.size(), 36):
			var c = geometry.corners[j]
			var p := at + Vector2(28 + j % 12 * 73, 528 + floori(j / 12.) * 41)
			chip(
				"mount_turn/" + str(c.id),
				Rect2(p, Vector2(65, 35)),
				str(c.id),
				view.race.motion.state.settings.selectedTurn == c.id
			)
	label(
		at + Vector2(28, 698),
		"Drag in Orbit to circle a car. A trackside camera follows the driver until you set a fixed aim.",
		14,
		MUTED
	)


func camera_action(hit: String) -> bool:
	if not view.race.native or not view.race.api.loaded:
		return true
	var s = view.screens
	var i: int = s.active
	var value := hit.get_slice("/", 1)
	match hit.get_slice("/", 0):
		"pane":
			view.activate(int(value))
		"assign":
			view.race.choose(int(value))
		"mode":
			if value == "trackside" and not s.mounts[i]:
				return start_placement("mount")
			view.race.following = true
			if value == "director":
				s.broadcast[i] = true
			else:
				s.modes[i] = value
		"pin":
			var car = view.race.models.get(view.race.driver(i))
			if car and car.visible:
				s.mounts[i] = view.race.road.session_point(s.cameras[i].position)
				s.aims[i] = view.race.road.session_point(car.position + Vector3.UP * .6)
				view.race.following = true
				s.modes[i] = "trackside"
		"mount", "aim":
			return start_placement(hit)
		"follow":
			s.aims[i] = {}
			view.race.following = true
			s.modes[i] = "trackside"
		"mount_turn":
			for c in view.race.motion.state.geometry.corners:
				if str(c.id) == value:
					view.placement = "mount"
					view.place_camera(Vector2(c.x, c.y), true)
					return true
		"lens":
			s.lenses[i] = clampf(s.fov(i) + 5 * int(value), 15., 110.)
		"height":
			var previous: float = s.heights[i]
			s.heights[i] = clampf(previous + int(value), 1., 160.)
			if s.mounts[i]:
				s.mounts[i].z += (s.heights[i] - previous) * 10.
		"telemetry":
			s.instruments[i] = not s.instruments[i]
		_:
			return false
	if hit.get_slice("/", 0) not in ["pane", "assign"]:
		view.race.update_selection()
	return false


func start_placement(kind: String) -> bool:
	if not view.map_only:
		view.act("map_only")
	view.placement = kind
	view.hud.queue_redraw()
	return true
