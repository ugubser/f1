extends AudioStreamPlayer
## One in-memory clip, scoped to this view. Only the API can select a clip.
var api
var download: HTTPRequest
var clip := ""
var failed := false
var last_time := -1.
var ended := false


func setup(client):
	api = client
	finished.connect(func(): ended = true)


func clear():
	if download:
		download.cancel_request()
		download.queue_free()
		download = null
	stop()
	stream_paused = false
	stream = null
	clip = ""
	failed = false
	ended = false
	last_time = -1.


func fetch(id: String):
	clear()
	clip = id
	var pattern := RegEx.new()
	pattern.compile("^[A-Za-z0-9_-]{1,300}$")
	if not pattern.search(id):
		failed = true
		return
	var request := HTTPRequest.new()
	download = request
	request.timeout = 35
	request.max_redirects = 0
	request.body_size_limit = 20 * 1024 * 1024
	add_child(request)
	var headers := PackedStringArray(["Authorization: Bearer " + api.token, "Accept: audio/mpeg"])
	if request.request(api.origin + "/api/v1/media/radio/" + id, headers) != OK:
		failed = true
		request.queue_free()
		download = null
		return
	var response: Array = await request.request_completed
	if request != download:
		return
	request.queue_free()
	download = null
	if response[0] != HTTPRequest.RESULT_SUCCESS or response[1] != 200 or response[3].is_empty():
		failed = true
		return
	var mp3 := AudioStreamMP3.load_from_buffer(response[3])
	if not mp3 or mp3.get_length() <= 0:
		failed = true
		return
	stream = mp3


func control(action: String, id := "", time := 0.):
	if api.busy or not api.loaded:
		return
	var body := {"action": action}
	if id:
		body.clipId = id
		if failed and id == clip:
			clear()
	if action == "seek":
		body.time = time
	await api.command(body, false, "/radio")


func _process(_delta):
	var item = api.motion.state.get("radio") if api.loaded else null
	if not item:
		if clip:
			clear()
		return
	if item.clipId != clip:
		fetch(item.clipId)
		return
	if not stream:
		return
	if ended:
		if not api.busy:
			ended = false
			control("stop")
		return
	if item.time != last_time:
		last_time = item.time
		var from := clampf(last_time, 0., stream.get_length())
		if from >= stream.get_length():
			ended = true
			return
		if not playing:
			play(from)
		else:
			seek(from)
	stream_paused = not item.playing
