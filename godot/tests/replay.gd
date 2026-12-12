extends SceneTree
## Use node godot/tests/replay.mjs. Never run integration checks against production.
var viewer
var race
var api
var failures := 0


func _initialize():
	run.call_deferred()


func check(value: bool, reason: String):
	if not value:
		push_error(reason)
		failures += 1


func wait_for_state(timeout := 10000):
	var deadline := Time.get_ticks_msec() + timeout
	await process_frame
	while (
		not api.loaded
		or race.first_load
		or api.busy
		or race.time < 0
		or race.shown == 0
		or api.motion.coverage < 0
		or race.previous_sequence != api.motion.state.sequence
	):
		if api.error or Time.get_ticks_msec() > deadline:
			push_error("Replay unavailable during integration checks: " + api.status)
			quit(1)
			await process_frame
			return
		await process_frame


func run():
	if not OS.get_environment("F1_API_URL").begins_with("http://127.0.0.1:"):
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	root.add_child(viewer)
	race = viewer.race
	api = race.api
	viewer.act("race")
	await wait_for_state(200000)
	var motion = api.motion
	check(
		motion.cars.size() == 20 and race.shown == 20,
		"Expected all 20 recorded positions in the opening window"
	)
	check(motion.state.session.key == 9523 and race.target == 16, "Expected Monaco and Leclerc")
	check(
		motion.state.playback.speed == 1 and not motion.state.playback.playing,
		"Start at 1×, paused"
	)
	var base: float = motion.state.playback.start
	var first: Vector3 = race.models[16].position
	check(first.distance_to(Vector3(-450.51, 2.73, 520.50)) < 0.2, "Pit lane registration")
	for t in [15, 42, 60, 600]:
		api.command({"action": "seek", "time": roundi(base + t * 1000)})
		await wait_for_state()
		check(absf(race.time - base - t * 1000) < 0.1, "Unexpected seek time")
		for n in race.markers:
			var raw = motion.cars[n].location
			if raw != null:
				var sample = motion.sample(n, race.time)
				check(
					not sample.is_empty() and sample.xy.distance_to(Vector2(raw.x, raw.y)) < 0.1,
					"REST and coordinate samples disagree"
				)
		if t == 42:
			check(
				race.models[16].position.distance_to(viewer.path[1208]) < 20,
				"Wrong hairpin alignment"
			)
	viewer.act("fairmont")
	await wait_for_state()
	check(race.time == base + 44500 and not race.following, "Fairmont bookmark")
	viewer.act("camera")
	await wait_for_state()
	var stamp: float = race.time
	for mode in ["onboard", "birdseye", "chase"]:
		viewer.act("camera")
		await wait_for_state()
		check(race.mode() == mode and viewer.camera.transform.is_finite(), "Wrong driver camera")
	viewer.act("next")
	await wait_for_state()
	check(
		race.target != 16 and motion.state.settings.selectedDriver == race.target, "Selection PATCH"
	)
	viewer.select_view(0)
	check(not race.following and viewer.preset == 0, "Fixed view")
	viewer.act("camera")
	await wait_for_state()
	check(race.following and race.mode() == "chase" and race.time == stamp, "Return to chase")
	var epoch: String = motion.state.motionEpoch
	viewer.act("lines")
	await wait_for_state()
	check(
		not motion.state.settings.overlays.estimatedLines and motion.state.motionEpoch != epoch,
		"Lines toggle"
	)
	for rate in [1, 10, 60]:
		api.command({"action": "speed", "speed": rate})
		await wait_for_state()
		var before: float = race.time
		viewer.act("play")
		await wait_for_state()
		await create_timer(1.7).timeout
		check(
			race.time > before + rate * 1400 and not motion.buffering, "Stream refill at %d×" % rate
		)
		viewer.act("play")
		await wait_for_state()
		var paused: float = race.time
		await create_timer(0.15).timeout
		check(race.time == paused, "Position advanced during pause")
	var id: String = api.view_path
	check(
		not api.receive({"sequence": api.sequence + 2}, Time.get_ticks_msec()),
		"Sequence gap accepted"
	)
	api.reconnect()
	check(motion.points.is_empty() and motion.state.is_empty(), "Old stream retained")
	await wait_for_state()
	check(api.view_path == id and motion.points.size() > 0, "Reconnect lost the view")
	await race.stop()
	check(not api.active and race.shown == 0 and motion.cars.is_empty(), "Replay cleanup")
	print("Native Monaco replay checks finished, failures = ", failures)
	quit(1 if failures else 0)
