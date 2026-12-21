extends Node
## A private API view. Credentials live only in memory and never follow redirects.
signal view_settled

const VIEWS := "/api/v1/views"
const DEFAULT_ORIGIN := "https://f1.tribecans.com"
var motion := preload("res://replay/motion.gd").new()
var origin := ""
var token := ""
var view_path := ""
var active := false
var changing_view := false
var busy := false
var status := ""
var error := ""
var socket: WebSocketPeer
var ticket := ""
var sequence := 0
var attempts := 0
var deadline := 0
var next_ping := 0
var last_packet := 0
var generation := 0
var loaded := false
var race_id := 9523
var live := false
var radio := preload("res://replay/radio.gd").new()


func _init():
	add_child(radio)
	radio.setup(self)


func valid_origin(value: String) -> bool:
	var pattern := RegEx.new()
	pattern.compile(
		"^((https://[A-Za-z0-9.-]+)|(http://(127[.]0[.]0[.]1|localhost)))(:[0-9]{1,5})?$"
	)
	return pattern.search(value) != null


func request(method: HTTPClient.Method, path: String, data: Dictionary = {}) -> Dictionary:
	var http := HTTPRequest.new()
	http.max_redirects = 0
	http.timeout = 65 if path == "/api/v1/f1/auth/login" else 12
	http.body_size_limit = 4194304
	add_child(http)
	var headers := PackedStringArray(["Accept: application/json"])
	if path != "/ui-config.json":
		headers.append("Authorization: Bearer " + token)
	var body := ""
	if method == HTTPClient.METHOD_POST or method == HTTPClient.METHOD_PATCH:
		headers.append("Content-Type: application/json")
		body = JSON.stringify(data)
	if http.request(origin + path, headers, method, body) != OK:
		http.queue_free()
		return {}
	var response: Array = await http.request_completed
	http.queue_free()
	if (
		response[0] != HTTPRequest.RESULT_SUCCESS
		or response[1] < 200
		or response[1] >= 300
		or response[1] == 204
	):
		return {}
	var parsed = JSON.parse_string(response[3].get_string_from_utf8())
	return parsed if parsed is Dictionary else {}


func authenticate() -> bool:
	var run := generation
	origin = OS.get_environment("F1_API_URL").trim_suffix("/")
	if origin.is_empty():
		origin = DEFAULT_ORIGIN
	if not valid_origin(origin):
		error = "Use HTTPS or a loopback API address."
		return false
	token = (
		OS.get_environment("F1_API_TOKEN")
		if OS.has_environment("F1_API_URL") and not OS.get_environment("F1_API_URL").is_empty()
		else ""
	)
	if token.is_empty():
		var config := await request(HTTPClient.METHOD_GET, "/ui-config.json")
		if run != generation:
			return false
		token = config.get("apiToken", "")
	if token.is_empty():
		error = "Cannot reach API configuration. Check the network or F1_API_URL."
		return false
	return true


func create_view(run: int, options: Dictionary) -> bool:
	var create_origin := origin
	var create_token := token
	changing_view = true
	var view := await request(HTTPClient.METHOD_POST, VIEWS, options)
	if run == generation:
		if view.has("id"):
			view_path = VIEWS + "/" + view.id
		else:
			fail("Cannot create a view. Check API access and available views.")
	elif view.has("id") and create_origin == origin and create_token == token:
		# The tour can reopen while the server is still creating the view.
		await request(HTTPClient.METHOD_DELETE, VIEWS + "/" + view.id)
	settle_view()
	return run == generation and not view_path.is_empty()


func start(id := 9523, delay_ms := 0):
	if active:
		return
	active = true
	race_id = id
	live = id == 0
	generation += 1
	var run := generation
	error = ""
	status = "Connecting…"
	# A quick restart can overlap the preceding POST or DELETE. Finish
	# releasing the old view under its original credentials first.
	if changing_view:
		await view_settled
		if run != generation:
			return
	if not await authenticate():
		if run == generation:
			fail(error)
		return
	var options := {"source": "live"} if live else {"source": "history", "raceId": id}
	if not await create_view(run, options):
		return
	var initial := {"cameras": [], "selectedDriver": null}
	if live:
		initial.liveDelayMs = delay_ms
	var settings := await request(HTTPClient.METHOD_PATCH, view_path, initial)
	if run != generation:
		return
	if not matches_view(settings):
		fail("Cannot configure this session.")
		return
	open_stream(run)


func open_stream(run: int):
	var credentials := await request(HTTPClient.METHOD_POST, view_path + "/stream-ticket")
	if run != generation:
		return
	if credentials.get("url") != "/api/v1/socket" or credentials.get("protocolVersion") != 1:
		reconnect()
		return
	ticket = credentials.ticket
	socket = WebSocketPeer.new()
	socket.inbound_buffer_size = 8388608
	sequence = 0
	last_packet = Time.get_ticks_msec()
	deadline = last_packet + 10000
	if socket.connect_to_url("ws" + origin.substr(4) + credentials.url) != OK:
		reconnect()


func command(data: Dictionary, settings := false, endpoint := "/playback"):
	var waiting_live := (
		live and settings and data.has("liveDelayMs") and not motion.state.is_empty()
	)
	if busy or (not loaded and not waiting_live):
		return
	busy = true
	var run := generation
	var result := await request(
		HTTPClient.METHOD_PATCH if settings else HTTPClient.METHOD_POST,
		view_path + ("" if settings else endpoint),
		data
	)
	if run != generation:
		return
	busy = false
	if not matches_view(result) or not motion.snapshot(result, Time.get_ticks_msec()):
		reconnect()


func drop_stream():
	radio.clear()
	generation += 1
	if socket:
		socket.close()
	socket = null
	ticket = ""
	busy = false
	loaded = false
	motion.reset()


func reconnect():
	drop_stream()
	if attempts >= 5:
		fail("Stream unavailable. Return to the tour and try again.")
		return
	attempts += 1
	status = "Reconnecting  %d / 5" % attempts
	var run := generation
	await get_tree().create_timer(minf(0.4 * attempts, 2)).timeout
	if run == generation:
		open_stream(run)


func fail(reason: String):
	drop_stream()
	status = "Unavailable"
	error = reason


func settle_view():
	changing_view = false
	view_settled.emit()


func stop():
	drop_stream()
	active = false
	attempts = 0
	status = ""
	error = ""
	var previous := view_path
	view_path = ""
	if previous:
		changing_view = true
		await request(HTTPClient.METHOD_DELETE, previous)
		settle_view()
	elif changing_view:
		# The first stop clears the UI immediately. A subsequent shutdown
		# still owns the pending request until the server has replied.
		await view_settled


func matches_view(data: Dictionary) -> bool:
	if data.get("id") != view_path.get_file() or not data.has("motionEpoch"):
		return false
	if live:
		return data.source == "live"
	return data.source == "history" and (data.session == null or data.session.key == race_id)


func receive(packet: Dictionary, now: int) -> bool:
	if packet.get("type") == "pong":
		motion.pong(packet.sentAt, now, packet.serverTime)
		return true
	if packet.get("sequence") != sequence + 1:
		return false
	sequence += 1
	match packet.type:
		"snapshot":
			if not matches_view(packet.state) or not motion.snapshot(packet.state, now):
				return false
			deadline = 0
			attempts = 0
		"state":
			if not motion.delta(packet):
				return false
		"coordinates":
			if not motion.coordinates(packet, now):
				return false
		_:
			return false
	return socket.send_text(JSON.stringify({"type": "ack", "sequence": sequence})) == OK


func _process(_delta):
	if not socket:
		return
	var now := Time.get_ticks_msec()
	socket.poll()
	if (
		socket.get_ready_state() == WebSocketPeer.STATE_CLOSED
		or (deadline > 0 and now > deadline)
		or now - last_packet > 16000
	):
		reconnect()
		return
	if socket.get_ready_state() != WebSocketPeer.STATE_OPEN:
		return
	if ticket:
		socket.send_text(JSON.stringify({"type": "auth", "ticket": ticket}))
		ticket = ""
		next_ping = 0
	if now >= next_ping:
		socket.send_text(JSON.stringify({"type": "ping", "sentAt": now}))
		next_ping = now + 5000
	while socket.get_available_packet_count() > 0:
		last_packet = now
		var bytes := socket.get_packet()
		var message = JSON.parse_string(bytes.get_string_from_utf8())
		if not message is Dictionary or not receive(message, now):
			reconnect()
			return
	if motion.state.is_empty():
		return
	var state := motion.state
	if live:
		loaded = state.status == "streaming"
		status = state.status.capitalize()
		return
	if state.status == "error":
		fail("Race could not load. Return to the tour and retry.")
		return
	loaded = state.status == "ready"
	if loaded:
		status = (
			"Buffering…"
			if motion.buffering
			else ("Playing" if state.playback.playing else "Paused")
		)
	else:
		status = "Loading  %d / %d" % [state.progress.completed, state.progress.total]
