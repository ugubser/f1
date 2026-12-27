extends RefCounted
## Control one private historical view. The server paces the recording. The
## physics ticks consume no more than the covered part of that same timeline.
enum Phase { ALIGN, READY, STARTING, PLAYING, DRAINED }
const Standings = preload("res://drive/standings.gd")
const MAX_DRIFT_MS := 1200.
const REFILL_MS := 15000

var api
var board: Standings
var phase := Phase.ALIGN
var status := ""
var error := ""
var interruption := ""
var epoch := ""
var generation := 0
var deadline := 0
var origin: float
var reference := {}
var checking := false
var verified := false


func _init(client, standings: Standings, trial := false):
	api = client
	board = standings
	if trial:
		reference = board.course.reference
	origin = board.course.start if reference.is_empty() else reference.start


func open():
	if api.active:
		api.stop()
	error = ""
	verified = false
	deadline = 0
	interruption = ""
	status = "Connecting…"
	phase = Phase.ALIGN
	api.start(int(board.course.session))


func hold(seconds: float):
	if phase == Phase.DRAINED:
		return
	phase = Phase.ALIGN
	deadline = 0
	prepare(seconds)


func prepare(seconds: float) -> bool:
	if phase == Phase.DRAINED:
		return true
	if api.error:
		error = api.error
	if error:
		return false
	if not api.loaded or api.busy:
		phase = Phase.ALIGN
		if not api.loaded:
			deadline = 0
		status = api.status if not api.loaded else "Synchronising…"
		return false
	var m = api.motion
	if phase == Phase.READY and generation == api.generation and epoch == m.state.motionEpoch:
		return true
	return synchronize(seconds)


func synchronize(seconds: float) -> bool:
	var m = api.motion
	phase = Phase.ALIGN
	if not board.matches(m.state, m.cars):
		error = "The 2024 %s recording is incomplete." % board.title.capitalize()
		return false
	if not reference.is_empty() and not verified:
		status = "Checking Leclerc’s lap…"
		if not checking:
			verify_reference()
		return false
	if not deadline:
		deadline = Time.get_ticks_msec() + REFILL_MS
	if Time.get_ticks_msec() > deadline:
		error = "No matching recording window. Check the connection."
		return false
	var target := origin + roundi(seconds * 1000.)
	if reference.is_empty():
		status = "Preparing the grid…" if not seconds else "Restoring the field…"
	else:
		status = "Preparing the recorded lap…" if not seconds else "Restoring the recorded lap…"
	if align(m, target):
		generation = api.generation
		epoch = m.state.motionEpoch
		phase = Phase.READY
		status = ""
		deadline = 0
	return phase == Phase.READY


## Only request splits once the private historical view has reached the
## recorded crossing. This has no effect on another viewer's timeline.
func verify_reference():
	checking = true
	var run: int = api.generation
	var system: Dictionary = await api.request(HTTPClient.METHOD_GET, "/api/v1/system")
	var ok: bool = system.get("apiVersion") == "1" and system.get("capabilities") is Dictionary
	if ok and api.generation == run and system.capabilities.get("lapTiming", false):
		await api.command({"action": "seek", "time": reference.start + reference.durationMs})
		if api.generation == run:
			var query := "/lap-timing?driver=%d&lap=%d" % [reference.driverNumber, reference.lap]
			var timing: Dictionary = await api.request(HTTPClient.METHOD_GET, api.view_path + query)
			ok = timing == reference
	# Older servers supply the same authenticated coordinates. For this
	# one verified lap the build also carries its original timing targets.
	checking = false
	if api.generation == run:
		verified = ok
		if not ok:
			error = "Cannot verify Leclerc’s recorded lap."


func align(motion, target: float) -> bool:
	var playback: Dictionary = motion.state.playback
	var estimates := reference.is_empty()
	# Seek also pauses. Align to the last simulated tick, never the time at
	# which a pause request happened to arrive over the network.
	if playback.playing or playback.time != target:
		api.command({"action": "seek", "time": target})
	elif playback.speed != 1:
		api.command({"action": "speed", "speed": 1})
	elif motion.state.settings.overlays.get("estimatedLines", estimates) != estimates:
		api.command({"overlays": {"estimatedLines": estimates}}, true)
	else:
		return motion.coverage >= minf(target + 250., playback.end)
	return false


func begin():
	if phase == Phase.READY:
		phase = Phase.STARTING
		deadline = Time.get_ticks_msec() + REFILL_MS
		api.command({"action": "play"})


func interrupt(message: String) -> float:
	interruption = message
	return 0.


func allowance(seconds: float, remainder: float, delta: float) -> float:
	interruption = ""
	if phase == Phase.DRAINED:
		return delta
	if not api.loaded or generation != api.generation:
		return interrupt("Recording interrupted. Check the connection.")
	var now := Time.get_ticks_msec()
	var motion = api.motion
	var state: Dictionary = motion.state
	var p: Dictionary = state.playback
	var at := origin + seconds * 1000.
	if (
		state.source != "history"
		or p.start != board.course.get("playbackStart", board.course.start)
		or p.speed != 1
		or p.end < board.course.start + board.last_recorded_ms
	):
		return interrupt("Replay settings changed. Run timing unverified.")
	if phase == Phase.STARTING and not started(motion, at, now):
		return 0.
	return covered_time(motion, at, now, remainder, delta)


func started(motion, at: float, now: int) -> bool:
	var state: Dictionary = motion.state
	var p: Dictionary = state.playback
	if now > deadline:
		interrupt("Recording timed out. Resume to retry.")
		return false
	if api.busy or state.motionEpoch == epoch or motion.coverage < at:
		return false
	# For a resume very close to the end, the first reply can already
	# be the server's automatic final pause.
	if (not p.playing and p.time != p.end) or absf(p.time - at) > MAX_DRIFT_MS:
		interrupt("Recording moved during the start.")
		return false
	epoch = state.motionEpoch
	phase = Phase.PLAYING
	deadline = 0
	return true


func covered_time(motion, at: float, now: int, remainder: float, delta: float) -> float:
	var state: Dictionary = motion.state
	var p: Dictionary = state.playback
	# The server pauses at the final sample and replaces its window. Allow
	# only that specific transition to complete the last few ticks.
	var ended: bool = not p.playing and p.time == p.end and p.end - at <= MAX_DRIFT_MS
	if not ended and (state.motionEpoch != epoch or not p.playing):
		return interrupt("Recording changed. Run timing unverified.")
	if ended and motion.coverage < p.end:
		if not deadline:
			deadline = now + REFILL_MS
		if now > deadline:
			return interrupt("Final recording window missing. Resume to retry.")
		return 0.
	var available: float = motion.time_ms(now) - at
	if motion.buffering or available < -MAX_DRIFT_MS or available > MAX_DRIFT_MS:
		return interrupt("Recording lost sync. Resume to rejoin.")
	if ended:
		return delta
	return clampf(available * .001 - remainder, 0., delta)


func drain():
	if phase != Phase.DRAINED:
		phase = Phase.DRAINED
		api.stop()
