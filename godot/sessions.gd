extends "res://panel.gd"
## The catalog uses its own HTTP client. Browsing seasons never interrupts the open view.
var catalog := preload("res://replay/client.gd").new()
var page := ""
var year := 2024
var races := []
var message := ""
var current := 0
var offset := 0
var live_status := ""
var connecting := false
var version: String = ProjectSettings.get_setting("application/config/version")


func setup(viewer):
	super.setup(viewer)
	add_child(catalog)
	hide()


func close():
	page = ""
	current += 1
	hide()


func open(which: String):
	page = which
	view.hud.visible = true
	view.hud.help_open = false
	view.hud.scrubbing = false
	view.hud.button_down = false
	buttons.clear()
	hover = ""
	show()
	queue_redraw()
	if page == "sessions":
		browse(year)


func browse(season: int):
	current += 1
	var run := current
	year = season
	offset = 0
	races.clear()
	buttons.clear()
	live_status = ""
	message = "Loading sessions…"
	queue_redraw()
	if not await catalog.authenticate():
		if run == current:
			message = catalog.error
			queue_redraw()
		return
	if run != current:
		return
	check_live(run)
	var data := await catalog.request(HTTPClient.METHOD_GET, "/api/v1/races?year=%d" % year)
	if run != current:
		return
	races = data.get("races", [])
	if races.is_empty():
		message = (
			"No completed races yet."
			if data.has("races")
			else "Season unavailable. Select the year to retry."
		)
	else:
		message = ""
	queue_redraw()


func check_live(run: int):
	var data := await catalog.request(HTTPClient.METHOD_GET, "/api/v1/live")
	if run == current:
		live_status = data.get("connection", {}).get("state", "unavailable")
		queue_redraw()


func connect_live():
	if connecting:
		return
	connecting = true
	var run := current
	queue_redraw()
	var result := await catalog.request(HTTPClient.METHOD_POST, "/api/v1/live/connect")
	connecting = false
	if run != current:
		return
	if result.has("connection"):
		view.open_session(0)
	else:
		live_status = "Could not connect. Check F1 sign-in in the web app."
	queue_redraw()


func _input(event):
	if not visible:
		return
	get_viewport().set_input_as_handled()
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode in [KEY_ESCAPE, KEY_O, KEY_P]:
			close()
	if not (event is InputEventMouseButton or event is InputEventMouseMotion):
		return
	var hit := hit_test(event.position)
	if hit != hover:
		hover = hit
		queue_redraw()
	if (
		not event is InputEventMouseButton
		or not event.pressed
		or event.button_index != MOUSE_BUTTON_LEFT
	):
		return
	if hit == "close":
		close()
	elif hit == "settings" or hit == "sessions":
		open(hit)
	elif hit.begins_with("year/"):
		browse(int(hit.get_slice("/", 1)))
	elif hit.begins_with("race/"):
		view.open_session(int(hit.get_slice("/", 1)))
	elif hit.begins_with("quality/"):
		view.set_quality(int(hit.get_slice("/", 1)))
	elif hit == "scenery":
		view.act("scenery")
	elif hit == "profile_fairmont":
		close()
		view.act("profile_fairmont")
	elif hit == "profile":
		close()
		view.benchmark.start(view)
	elif hit == "connect":
		connect_live()
	elif hit == "more":
		offset = 26 if offset == 0 else 0
	queue_redraw()


func _process(_delta):
	if visible and page == "settings" and Engine.get_process_frames() % 15 == 0:
		queue_redraw()


func _draw():
	if not visible:
		return
	buttons.clear()
	draw_rect(Rect2(Vector2.ZERO, size), Color("030810ba"))
	var dimensions := Vector2(940, 734) if page == "sessions" else Vector2(694, 530)
	var at := (size - dimensions) / 2
	box(Rect2(at, dimensions), PANEL, 18)
	label(
		at + Vector2(30, 46),
		"Sessions" if page == "sessions" else "Settings",
		26,
		Color.WHITE,
		true
	)
	chip("close", Rect2(at + Vector2(dimensions.x - 80, 17), Vector2(56, 36)), "Esc")
	if page == "sessions":
		draw_catalog(at)
	else:
		draw_settings(at)


func draw_catalog(at: Vector2):
	chip("settings", Rect2(at + Vector2(670, 17), Vector2(176, 36)), "Settings    v" + version)
	var latest: int = Time.get_date_dict_from_system(true).year
	for season in range(2023, latest + 1):
		chip(
			"year/%d" % season,
			Rect2(at + Vector2(30 + (season - 2023) * 85, 70), Vector2(76, 36)),
			str(season),
			season == year
		)
	label(at + Vector2(590, 94), "COMPLETED RACES     /     OPENF1", 13, MUTED, true)
	if races.is_empty():
		label(at + Vector2(30, 176), message, 16, MUTED)
	if races.size() > 26:
		chip(
			"more", Rect2(at + Vector2(476, 70), Vector2(85, 36)), "More" if not offset else "Back"
		)
	for i in mini(26, races.size() - offset):
		var race: Dictionary = races[i + offset]
		var p := at + Vector2(30 + (i % 2) * 446, 124 + floori(i / 2.) * 38)
		var key := int(race.session_key)
		var native: bool = key in view.Venues.RACES
		var rect := Rect2(p, Vector2(434, 34))
		box(rect, Color("253844") if native else Color("182130"), 6)
		button("race/%d" % key, rect)
		label(p + Vector2(12, 22), str(race.date_start).substr(5, 5), 13, MUTED)
		label(p + Vector2(75, 23), str(race.circuit_short_name).left(21), 15, Color.WHITE, true)
		label(
			p + Vector2(259, 22),
			{"United Arab Emirates": "UAE", "United States of America": "United States"}.get(
				race.country_name, str(race.country_name).left(17)
			),
			13,
			MUTED
		)
		label(p + Vector2(395, 23), "3D" if native else "2D", 14, GREEN if native else MUTED, true)
	draw_line(at + Vector2(30, 623), at + Vector2(910, 623), Color("354054"))
	label(at + Vector2(31, 660), "Live timing    /    2D", 18, Color.WHITE, true)
	label(
		at + Vector2(31, 689),
		(
			"Connecting…"
			if connecting
			else live_status.capitalize() if live_status.length() < 25 else live_status
		),
		14,
		MUTED
	)
	if live_status and live_status != "unavailable" and not connecting:
		chip("race/0", Rect2(at + Vector2(539, 651), Vector2(162, 43)), "Open live view")
		if live_status not in ["streaming", "connecting", "reconnecting"]:
			chip("connect", Rect2(at + Vector2(715, 651), Vector2(193, 43)), "Connect to F1", true)


func draw_settings(at: Vector2):
	var api = view.race.api
	var engine := Engine.get_version_info()
	label(
		at + Vector2(30, 85),
		(
			"F1 Replay   v%s      /      Godot %d.%d.%d"
			% [version, engine.major, engine.minor, engine.patch]
		),
		16,
		MUTED
	)
	var connected: bool = not api.motion.state.is_empty()
	var status: String = api.status if api.active else "Offline tour"
	var origin: String = (
		api.origin if api.origin else OS.get_environment("F1_API_URL").trim_suffix("/")
	)
	if not origin:
		origin = api.DEFAULT_ORIGIN
	if not api.valid_origin(origin):
		origin = "Invalid backend address"
	label(at + Vector2(30, 122), origin.left(44), 16, Color.WHITE, true)
	label(
		at + Vector2(432, 122),
		("Connected · " if connected else "") + status,
		15,
		GREEN if connected else MUTED
	)
	label(at + Vector2(30, 181), "GRAPHICS    /    TARGET 60 FPS", 14, MUTED, true)
	for i in view.PROFILES.size():
		chip(
			"quality/%d" % i,
			Rect2(at + Vector2(30 + i * 161, 199), Vector2(150, 40)),
			view.PROFILES[i],
			i == view.profile
		)
	label(at + Vector2(30, 272), RenderingServer.get_video_adapter_name().left(64), 15)
	label(
		at + Vector2(30, 305),
		(
			view.benchmark.description(view)
			+ "   ·   %d%% scale" % roundi(view.get_viewport().scaling_3d_scale * 100)
		),
		15,
		MUTED
	)
	chip(
		"scenery",
		Rect2(at + Vector2(439, 337), Vector2(193, 42)),
		"Scenery motion   " + ("ON" if view.scenery.enabled else "OFF"),
		view.scenery.enabled
	)
	var ready: bool = (
		not api.active or (api.loaded and (api.live or api.motion.state.playback.playing))
	)
	if ready:
		chip(
			"profile",
			Rect2(at + Vector2(30, 337), Vector2(215, 42)),
			"Profile for 10 seconds",
			true
		)
	else:
		label(at + Vector2(30, 365), "Play to profile this view.", 15, MUTED)
	if (
		view.race.circuit == view.race.MONACO
		and view.race.native
		and api.loaded
		and not api.busy
		and api.motion.state.playback.speed == 1
	):
		chip(
			"profile_fairmont",
			Rect2(at + Vector2(259, 337), Vector2(164, 42)),
			"Fairmont test",
			false
		)
	if view.benchmark.report:
		label(at + Vector2(30, 413), view.benchmark.scene, 15, MUTED)
		label(at + Vector2(30, 441), view.benchmark.report, 16, GREEN, true)
	chip("sessions", Rect2(at + Vector2(30, 466), Vector2(157, 39)), "Sessions   ▾")
	label(at + Vector2(217, 490), "OpenF1   ·   Map © OpenStreetMap contributors", 14, MUTED)
