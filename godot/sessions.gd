extends "res://workspace.gd"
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
const MONTHS := [
	"All months",
	"January",
	"February",
	"March",
	"April",
	"May",
	"June",
	"July",
	"August",
	"September",
	"October",
	"November",
	"December"
]
var month := 0
var circuit_filter := 0
var circuits := {}
var picker := ""
var signed_in := false
var notice := ""
var expiry := ""
var login := ConfirmationDialog.new()
var fields := VBoxContainer.new()
var email: LineEdit
var password: LineEdit
var delay_dialog := ConfirmationDialog.new()
var seconds := SpinBox.new()
var version: String = ProjectSettings.get_setting("application/config/version")


func setup(viewer):
	super.setup(viewer)
	add_child(catalog)
	login.title = "Sign in to the shared F1 account"
	login.ok_button_text = "Sign in"
	add_child(login)
	login.add_child(fields)
	var hint := Label.new()
	hint.text = "Only the server keeps your F1 token. Connect separately."
	fields.add_child(hint)
	create_fields()
	login.canceled.connect(clear_login)
	login.confirmed.connect(submit_login)
	delay_dialog.title = "TV delay for this viewer"
	add_child(delay_dialog)
	seconds.max_value = 300
	seconds.step = .1
	seconds.suffix = "seconds"
	delay_dialog.add_child(seconds)
	delay_dialog.confirmed.connect(
		func():
			seconds.apply()
			view.set_delay(roundi(seconds.value * 1000))
			queue_redraw()
	)
	hide()


func close():
	page = ""
	picker = ""
	current += 1
	hide()


func open(which: String):
	page = which
	picker = ""
	first_event = 0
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
	if year != season:
		circuit_filter = 0
		month = 0
		circuits.clear()
	year = season
	offset = 0
	races.clear()
	buttons.clear()
	live_status = ""
	notice = ""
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
	var query := "/api/v1/races?year=%d" % year
	if month:
		query += "&month=%d" % month
	if circuit_filter:
		query += "&circuit=%d" % circuit_filter
	var data := await catalog.request(HTTPClient.METHOD_GET, query)
	if run != current:
		return
	circuits = {0: "All circuits"}
	for circuit in data.get("circuits", []):
		circuits[int(circuit.id)] = circuit.name
	races = data.get("races", [])
	if races.is_empty():
		message = (
			"No completed races match these filters."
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
		var auth: Dictionary = data.get("auth", {})
		signed_in = auth.get("signedIn", false)
		expiry = ""
		if signed_in and auth.get("expiresAt"):
			expiry = (
				"Sign-in expires "
				+ Time.get_datetime_string_from_unix_time(int(auth.expiresAt / 1000.), true)
				+ " UTC"
			)
		queue_redraw()


func create_fields():
	email = LineEdit.new()
	password = LineEdit.new()
	email.placeholder_text = "F1 account email"
	email.max_length = 320
	password.placeholder_text = "F1 password"
	password.max_length = 4096
	password.secret = true
	password.context_menu_enabled = false
	fields.add_child(email)
	fields.add_child(password)
	email.text_submitted.connect(func(_text): password.grab_focus())
	password.text_submitted.connect(
		func(_text):
			login.hide()
			submit_login()
	)


func clear_login():
	# Destroy the editing history along with the fields.
	for edit in [email, password]:
		edit.clear()
		fields.remove_child(edit)
		edit.queue_free()
	create_fields()


func submit_login():
	var credentials := {"email": email.text.strip_edges(), "password": password.text}
	clear_login()
	if not credentials.email or not credentials.password:
		notice = "Enter your email and password."
		queue_redraw()
		return
	await shared_action("login", credentials)


func shared_action(action: String, data := {}):
	if connecting:
		return
	connecting = true
	notice = ""
	if action in ["disconnect", "logout"] and view.race.api.active and view.race.api.live:
		view.open_session(-1)
	var run := current
	queue_redraw()
	var route := "/api/v1/f1/auth/" if action in ["login", "logout"] else "/api/v1/live/"
	var result := await catalog.request(HTTPClient.METHOD_POST, route + action, data)
	data.clear()
	connecting = false
	if page == "sessions":
		if run == current and action == "connect" and result.has("connection"):
			view.open_session(0)
			return
		if not result:
			notice = (
				"Check credentials and any required verification on formula1.com."
				if action == "login"
				else "Request failed. Check your connection and F1 sign-in."
			)
		await check_live(current)
	queue_redraw()


func connect_live():
	await shared_action("connect")


func select_filter(kind: String, id: int):
	if kind == "month":
		month = id
	else:
		circuit_filter = id
	picker = ""
	await browse(year)


func _input(event):
	if not visible or login.visible or delay_dialog.visible:
		return
	get_viewport().set_input_as_handled()
	if event is InputEventKey and event.pressed and not event.echo:
		if picker and event.keycode == KEY_ESCAPE:
			picker = ""
			queue_redraw()
		elif event.keycode in [KEY_ESCAPE, KEY_O, KEY_P]:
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
	if picker:
		if hit.begins_with("filter_id/"):
			select_filter(picker, int(hit.get_slice("/", 1)))
		picker = ""
	elif hit in ["month", "circuit"]:
		picker = hit
	elif hit == "login":
		login.popup_centered(Vector2i(510, 190))
		email.grab_focus()
	elif hit == "tv_delay":
		seconds.value = view.screens.delay_ms / 1000.
		delay_dialog.popup_centered(Vector2i(345, 110))
		seconds.get_line_edit().grab_focus()
		seconds.get_line_edit().select_all()
	elif hit in ["logout", "disconnect"]:
		shared_action(hit)
	elif hit == "close":
		close()
	elif page == "notes":
		notebook_action(hit, event.position)
	elif page == "cameras":
		if camera_action(hit):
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
	if (
		visible
		and page in ["notes", "cameras", "settings"]
		and Engine.get_process_frames() % 6 == 0
	):
		queue_redraw()


func _draw():
	if not visible:
		return
	buttons.clear()
	draw_rect(Rect2(Vector2.ZERO, size), Color("030810ba"))
	var dimensions := Vector2(940, 734) if page != "settings" else Vector2(694, 530)
	var at := (size - dimensions) / 2
	box(Rect2(at, dimensions), PANEL, 18)
	label(
		at + Vector2(30, 46),
		(
			{
				"notes": "Race notebook",
				"cameras": "Cameras",
				"settings": "Settings",
				"sessions": "Sessions"
			}
			. get(page, "")
		),
		26,
		Color.WHITE,
		true
	)
	chip("close", Rect2(at + Vector2(dimensions.x - 80, 17), Vector2(56, 36)), "Esc")
	if page in ["notes", "cameras"] and not view.race.api.loaded:
		label(at + Vector2(28, 120), "Waiting for session data…", 16, MUTED)
	elif page == "notes":
		notebook(at)
	elif page == "cameras":
		cameras(at)
	elif page == "sessions":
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
	chip(
		"month", Rect2(at + Vector2(502, 70), Vector2(160, 36)), MONTHS[month] + "   ▾", month != 0
	)
	chip(
		"circuit",
		Rect2(at + Vector2(672, 70), Vector2(238, 36)),
		str(circuits.get(circuit_filter, "All circuits")) + "   ▾",
		circuit_filter != 0
	)
	if races.is_empty():
		label(at + Vector2(30, 176), message, 16, MUTED)
	if races.size() > 26:
		chip(
			"more", Rect2(at + Vector2(406, 70), Vector2(85, 36)), "More" if not offset else "Back"
		)
	for i in mini(26, races.size() - offset):
		var race: Dictionary = races[i + offset]
		var p := at + Vector2(30 + (i % 2) * 446, 124 + floori(i / 2.) * 38)
		var key := int(race.session_key)
		var native: bool = race.circuit_short_name in view.calendar.sites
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
	label(at + Vector2(30, 659), "Shared live timing", 17, Color.WHITE, true)
	label(at + Vector2(30, 686), "Working…" if connecting else live_status.capitalize(), 14, MUTED)
	label(
		at + Vector2(30, 714),
		notice if notice else "Sign-out and disconnect affect everyone using this server.",
		13,
		MUTED
	)
	if expiry:
		label(at + Vector2(570, 714), expiry, 13, MUTED)
	chip(
		"tv_delay",
		Rect2(at + Vector2(216, 645), Vector2(147, 42)),
		"TV delay    %.1f s" % (view.screens.delay_ms / 1000.)
	)
	if live_status and live_status != "unavailable" and not connecting:
		chip(
			"logout" if signed_in else "login",
			Rect2(at + Vector2(375, 645), Vector2(142, 42)),
			"Sign out" if signed_in else "Sign in to F1"
		)
		chip("race/0", Rect2(at + Vector2(529, 645), Vector2(170, 42)), "Open live view")
		if live_status in ["streaming", "waiting", "connecting", "reconnecting", "stale"]:
			chip(
				"disconnect",
				Rect2(at + Vector2(711, 645), Vector2(199, 42)),
				"Disconnect shared feed",
				true
			)
		elif signed_in:
			chip("connect", Rect2(at + Vector2(711, 645), Vector2(199, 42)), "Connect to F1", true)
	if picker:
		buttons.clear()
		box(Rect2(at + Vector2(16, 112), Vector2(907, 610)), PANEL, 9)
		var ids := range(MONTHS.size()) if picker == "month" else circuits.keys()
		for i in ids.size():
			var id: int = ids[i]
			var title: String = MONTHS[id] if picker == "month" else circuits[id]
			var selected: bool = month == id if picker == "month" else circuit_filter == id
			chip(
				"filter_id/%d" % id,
				Rect2(
					at + Vector2(30 + (i % 2) * 446, 123 + floori(i / 2.) * 41), Vector2(434, 36)
				),
				title,
				selected
			)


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
		and api.race_id == view.race.MONACO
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
