extends SceneTree
## Recorded challenges and ordinary Drive actions, with an isolated
## record file. Run locally or through grand_prix.mjs --trial for #16.
const V = preload("res://venues.gd")
const MISSED := {
	V.MONZA: [2, "Roggia", 2050],
	V.MONACO: [2, "Fairmont", 1190],
	V.SINGAPORE: [3, "Anderson Bridge", 2730],
	V.VEGAS: [3, "Sphere", 1940],
	V.BAKU: [3, "Castle", 2710],
	V.MIAMI: [5, "Turnpike", 3370],
}
var viewer
var drive
var trial
var api
var failures := 0
var checks := 0
var captures := OS.get_environment("F1_GP_CAPTURE")
var scenario := OS.get_environment("F1_TRIAL_REFERENCE")
var images := {}
var files := []


func check(ok: bool, why: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(why)


func _initialize():
	run.call_deferred()


func choose(key: String):
	if captures:
		drive.panel.queue_redraw()
		await RenderingServer.frame_post_draw
		if not drive.panel.buttons.has(key):
			check(false, "Button not available: " + key)
			return
		var click := InputEventMouseButton.new()
		click.button_index = MOUSE_BUTTON_LEFT
		click.position = (
			drive.panel.get_viewport_transform() * drive.panel.buttons[key].get_center()
		)
		click.pressed = true
		Input.parse_input_event(click)
		Input.flush_buffered_events()
		click = click.duplicate()
		click.pressed = false
		Input.parse_input_event(click)
		Input.flush_buffered_events()
	else:
		drive.action(key)


func capture(key: String):
	if not captures:
		return
	drive.panel.queue_redraw()
	await RenderingServer.frame_post_draw
	images[key] = root.get_texture().get_image()


func press(code: Key, down := true):
	var event := InputEventKey.new()
	event.keycode = code
	event.physical_keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func start():
	await choose("pause")
	check(not drive.paused and drive.started, "Could not start from neutral")
	var pos: Vector2 = drive.car.position
	press(KEY_W)
	for i in 179:
		drive.update(1. / 60.)
	check(drive.car.position == pos and trial.countdown > 0., "Moved during countdown")
	check(is_equal_approx(drive.car.speed * 3.6, drive.track.rolling_kmh), "Wrong flying start")
	check(not drive.car.lap.number and not trial.ghost.visible, "Timed before crossing")
	drive.update(.05)
	check(trial.countdown == 0., "Countdown did not end")


func check_close_pass():
	var trace := preload("res://drive/lap_trace.gd").new()
	trace.stations = PackedFloat32Array([0., 2.])
	trace.times = PackedInt32Array([0, 32])
	check(trace.passage_at(2.5, 3., 48., 50.) == 40., "Lost sub-frame delta")
	check(trace.passage_at(3.1, 3., 48., 50.) == -1., "Extrapolated past current car")
	check(trace.passage_at(2.5, 3., 120., 50.) == -1., "Bridged lost samples")
	check(trace.time_at(2.5) == -1. and trace.times.size() == 2, "Mutated saved trace")


func run():
	check_close_pass()
	if scenario and not OS.get_environment("F1_API_URL").begins_with("http://127.0.0.1:"):
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = (
		"user://trial-test-%d-%d.cfg" % [OS.get_process_id(), Time.get_ticks_usec()]
	)
	root.add_child(viewer)
	viewer.set_process(false)
	if not viewer.drive:
		viewer.open_drive()
	viewer.set_quality(3)
	drive = viewer.drive
	drive.controls.select(-1)
	api = viewer.race.api
	files.append(drive.controls.file)
	await process_frame
	await choose("start/trial")
	trial = drive.trial
	files.append(trial.path())
	check(not api.active and trial.available and not trial.best.duration, "New offline trial")
	check(drive.car.trace and trial.ghost and trial.key.ends_with("-s2-b2-p1"), "Trial setup")
	await capture("trial-setup")
	if scenario:
		await recorded()
	else:
		await offline()
	press(KEY_W, false)
	drive.update(0.)
	press(KEY_S, false)
	var ghost = trial.ghost
	drive.pause()
	drive.action("solo")
	check(not is_instance_valid(ghost) and not drive.car.trace, "Leaked ghost or lap recorder")
	check(not api.active and not drive.gp and not drive.trial, "Mode switch leaked state")
	check(
		drive.track.vehicle.axles.size() == 1 and drive.track.vehicle.projections.size() == 1,
		"Leaked ghost resources"
	)
	drive.action("tour")
	await create_timer(.3).timeout
	viewer.queue_free()
	await process_frame
	for path in files:
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	for label in images:
		check(images[label].save_png(captures.path_join(label + ".png")) == OK, "Capture " + label)
	print(
		"Time trial ",
		scenario if scenario else "offline",
		" • ",
		checks,
		" checks • ",
		failures,
		" failures"
	)
	quit(int(failures > 0))


func prepare():
	var limit := Time.get_ticks_msec() + 100000
	while not trial.available and not trial.feed.error and Time.get_ticks_msec() < limit:
		drive.update(1. / 60.)
		await process_frame
	if not trial.available and scenario != "mismatch":
		check(false, "Cannot prepare recorded lap: " + trial.feed.error + " / " + trial.feed.status)


func hold_both():
	var elapsed: float = drive.car.lap.elapsed
	var transform: Transform3D = trial.ghost.transform
	press(KEY_W, false)
	drive.update(0.)
	drive.action("pause")
	await prepare()
	await create_timer(.25).timeout
	drive.update(.125)
	check(drive.paused and drive.car.lap.elapsed == elapsed, "Player moved during pause")
	check(trial.ghost.transform == transform, "Ghost moved during pause")
	if trial.online and api.loaded:
		var state: Dictionary = api.motion.state.playback
		check(
			not state.playing and state.time == trial.feed.origin + roundi(elapsed * 1000.),
			"Pause timeline"
		)
	drive.action("steering_help/0")
	check(drive.controls.steering_help == 2, "Changed aids mid-lap")
	await capture("trial-paused")
	drive.action("pause")
	check(not drive.paused, "Could not resume")
	press(KEY_W)


func play_until(condition: Callable, label: String):
	var expires := Time.get_ticks_msec() + 15000
	var previous := Time.get_ticks_usec()
	while not condition.call():
		if Time.get_ticks_msec() > expires:
			check(false, "Timeout waiting for " + label + " / " + drive.reason)
			return
		await process_frame
		var now := Time.get_ticks_usec()
		viewer._process(minf(.125, (now - previous) * .000001))
		previous = now


func check_ghost():
	var at: float = trial.feed.origin + drive.car.lap.elapsed * 1000.
	var sample: Dictionary = api.motion.sample(16, at)
	check(not sample.is_empty() and not sample.stale, "Missing source position")
	if sample.is_empty():
		return
	var projection = drive.track.vehicle.projections[trial.ghost]
	var expected: Transform3D = drive.track.road.sample_pose(sample, projection)
	check(trial.ghost.visible and trial.ghost.transform.is_equal_approx(expected), "Ghost drift")


func rejoin():
	var view: String = api.view_path
	var generation: int = api.generation
	await start()
	await play_until(func(): return drive.car.lap.elapsed > 2., "first crossing")
	check_ghost()
	press(KEY_L)
	press(KEY_L, false)
	await play_until(func(): return drive.car.lap.elapsed > 2.2, "hidden ghost")
	check(not trial.ghost.visible and is_finite(trial.gap_ms), "Hidden ghost lost timing")
	press(KEY_L)
	press(KEY_L, false)
	await play_until(func(): return trial.ghost.visible, "restored ghost")
	check_ghost()
	api.socket.close()
	await play_until(func(): return drive.paused and api.generation != generation, "closed socket")
	var held: float = drive.car.lap.elapsed
	var transform: Transform3D = trial.ghost.transform
	await prepare()
	check(api.view_path == view and trial.feed.verified, "Reconnect replaced the challenge")
	check(drive.car.lap.elapsed == held and drive.car.throttle == 0., "Power during reconnect")
	check(
		trial.ghost.transform == transform and not api.motion.state.playback.playing, "Ghost moved"
	)
	check(
		api.motion.state.playback.time == trial.feed.origin + roundi(held * 1000.),
		"Reconnect at wrong time"
	)
	drive.action("pause")
	check(drive.paused, "Resumed with throttle held")
	press(KEY_W, false)
	drive.update(0.)
	drive.action("pause")
	press(KEY_W)
	await play_until(func(): return drive.car.lap.elapsed > held + .3, "resume")
	check_ghost()
	press(KEY_R)
	press(KEY_R, false)
	press(KEY_W, false)
	drive.update(0.)
	await prepare()
	check(drive.paused and not drive.started and not drive.car.lap.number, "Restart on track")
	check(trial.reference_path.times.is_empty() and not trial.ghost.visible, "Stale reference")
	check(not trial.best.duration and not is_finite(trial.gap_ms), "Partial lap counted")
	check(api.view_path == view and api.motion.state.playback.time == trial.feed.origin, "Rewind")
	print("Leclerc ghost, socket recovery at %.3f s and restart passed" % held)


func recorded():
	await choose("leclerc")
	await prepare()
	if scenario == "mismatch":
		check(
			not trial.available and trial.feed.error.contains("verify"),
			"Mismatched splits accepted"
		)
		drive.resume()
		check(drive.paused, "Started a rejected challenge")
		drive.action("best")
		check(not api.active and trial.available and not trial.online, "No offline fallback")
		return
	if not trial.available:
		return
	var feed = trial.feed
	check(trial.online and api.active and feed.verified, "Unchecked reference")
	var reference: Array = {
		9472: [36, [30063, 70713, 94090]],
		9480: [50, [33750, 62418, 91632]],
		9488: [56, [28044, 45616, 79813]],
		9496: [53, [34141, 76646, 95044]],
		9507: [56, [30383, 65400, 91084]],
		9515: [27, [25221, 53011, 79935]],
		9523: [71, [19719, 55220, 75162]],
		9531: [39, [25534, 52874, 86012]],
		9539: [53, [22828, 54290, 77956]],
		9550: [55, [17565, 48555, 69584]],
		9558: [43, [28997, 65103, 89748]],
		9566: [29, [29667, 58818, 82182]],
		9574: [33, [31115, 77965, 107013]],
		9582: [62, [25279, 52335, 74585]],
		9590: [29, [27336, 55637, 83229]],
		9598: [44, [38405, 81926, 107067]],
		9606: [46, [28214, 68583, 95371]],
		9617: [39, [26334, 65354, 97834]],
		9625: [61, [28197, 59417, 80156]],
		9636: [60, [20831, 63833, 81631]],
		9644: [40, [27381, 59635, 95674]],
		9655: [53, [31086, 59338, 83242]],
		9662: [51, [17701, 55695, 88018]],
		9673: [33, [26529, 56358, 99384]],
	}[drive.track.id]
	var expected: Array = reference[1]
	check(trial.target == PackedInt32Array(expected), "Reference splits")
	check(feed.reference.lap == reference[0], "Wrong reference lap")
	check(api.motion.state.playback.time == feed.origin, "Wrong time origin")
	check(not api.motion.state.settings.overlays.estimatedLines, "Using estimated line")
	await capture("trial-leclerc")
	if scenario == "recording":
		await rejoin()
	await start()
	var previous := Time.get_ticks_usec()
	var limit := Time.get_ticks_msec() + 2 * int(expected[-1]) + 30000
	var after_finish: float = expected[-1] * .001 + 2.
	var checkpoints := [3., 12., 31., 60., after_finish]
	var paused_once := false
	var ticks := 0
	var gaps := 0
	var visible := 0
	var max_separation := 0.
	while not drive.paused and Time.get_ticks_msec() < limit:
		await process_frame
		var now := Time.get_ticks_usec()
		viewer._process(minf(.125, (now - previous) * .000001))
		previous = now
		var t: float = drive.car.lap.elapsed
		if t > 1. and t * 1000. < expected[-1] - 200:
			ticks += 1
			gaps += int(is_finite(trial.gap_ms))
			visible += int(trial.ghost.visible)
			max_separation = maxf(
				max_separation, drive.model.position.distance_to(trial.ghost.position)
			)
		if not paused_once and t > 20.:
			paused_once = true
			await hold_both()
			previous = Time.get_ticks_usec()
		if not checkpoints.is_empty() and t > checkpoints[0]:
			var when: float = checkpoints.pop_front()
			print(
				(
					"Lap %d at %.3f s  •  player %.2f  •  gap %.3f s  •  ghost "
					% [feed.reference.lap, t, drive.car.station, trial.gap_ms * .001]
				),
				trial.ghost.visible
			)
			await capture("lec-%02d" % int(when))
			if when == after_finish:
				# Leclerc finished only six seconds ahead in Montréal. At a
				# point short of the stripe the gap must exceed the time
				# elapsed since his finish, whatever the reference pace.
				var since_flag: float = t * 1000. - expected[-1]
				check(
					is_finite(trial.gap_ms) and trial.gap_ms > since_flag,
					"Delta reset after #16 finished"
				)
				check(
					not trial.ghost.visible and not api.active and not drive.paused,
					"Ghost beyond finish"
				)
	check(visible > ticks * .95 and ticks > 100, "Incomplete poses")
	check(gaps > ticks * .92 and max_separation > 100., "Missing comparison or static ghost")
	check(paused_once and checkpoints.is_empty(), "Stopped early: " + drive.reason)
	check(trial.finished and trial.valid and trial.saved and trial.personal_best, "Recorded finish")
	check(
		trial.reference_ms == expected[-1] and trial.target.size() == 3,
		"Comparison replaced by player"
	)
	await capture("trial-recorded-result")
	await review("recorded")
	print(
		(
			"Recorded trial  •  %d/%d poses  •  %d deltas  •  player %.3f s"
			% [visible, ticks, gaps, drive.car.lap.last_time]
		)
	)
	if scenario == "recording":
		press(KEY_W, false)
		press(KEY_ENTER)
		press(KEY_ENTER, false)
		await prepare()
		check(trial.feed.verified and api.loaded and not trial.finished, "New recorded attempt")
		check(api.motion.state.playback.time == feed.origin, "Wrong origin after finish")
		await choose("best")
		check(not api.active and not trial.online and trial.available, "Still using the stream")
		check(trial.best.duration > 0 and trial.reference_ms == trial.best.duration, "Lost best")


func steps(count: int):
	for i in count:
		if drive.paused:
			break
		drive.update(1. / 60.)


# The flying starts have different approach speeds and distances.
# Bound the wait, and check each split just after the actual track crossing.
func reach(station: float):
	for i in 60 * 180:
		if drive.car.lap.number == 1 and drive.car.station >= station:
			return
		if drive.paused:
			break
		drive.update(1. / 60.)
	check(false, "Could not reach station %d on the flying lap" % station)


func review(label: String):
	var rows: Array[Vector2i] = trial.sections
	check(rows.size() == trial.car.track.sections.size(), "Missing corner results")
	for row in rows:
		check(row.x > 0, "Missing player crossing")
		if label == "first":
			check(row.y == 0, "Compared first lap against itself")
		else:
			check(row.y > 0, "Missing reference passage")
	if label == "recorded":
		print("Recorded section times (you, LEC) in ms • ", rows)
	if label == "local":
		check(rows[0].x > rows[0].y, "Did not measure the lost time in the first section")
	var before: int = api.generation
	press(KEY_TAB)
	press(KEY_TAB, false)
	check(drive.choosing and trial.finished and drive.paused, "Cannot open corner review")
	check(drive.selected_corner == trial.CornerPractice.biggest_loss(rows), "Wrong suggestion")
	await capture(label + "-review")
	await choose("choose")
	check(not drive.choosing and trial.finished and not drive.practice, "Lost result on back")
	check(api.generation == before, "Review opened a view")


func offline():
	var id: String = trial.key
	for aid in ["steering_help", "braking_help", "power_return"]:
		var level: int = drive.controls.get(aid)
		await choose(aid + "/0")
		check(id != trial.key, "Aid not isolated " + aid)
		await choose(aid + "/" + str(level))
		check(id == trial.key, "Settings did not return to original group")
	await start()
	steps(45)
	await capture("approach")
	check(not trial.ghost.visible and not drive.car.lap.number, "Ghost before stripe")
	reach(52.)
	check(drive.car.lap.number == 1 and drive.car.lap.elapsed < 4., "Rolling time included")
	check(not trial.ghost.visible and not is_finite(trial.gap_ms), "No previous record")
	await hold_both()
	reach(drive.track.sectors[0] + 5.)
	check(drive.car.lap.splits.size() == 1 and drive.car.lap.sector == 2, "Missing first sector")
	reach(drive.track.sectors[1] + 5.)
	check(drive.car.lap.splits.size() == 2 and drive.car.lap.sector == 3, "Missing second sector")
	steps(60 * 100)
	press(KEY_W, false)
	drive.update(0.)
	check(drive.paused and trial.finished and trial.valid, "Timed lap did not finish")
	check(
		trial.personal_best and trial.saved and FileAccess.file_exists(trial.path()), "No saved lap"
	)
	check(not api.active and api.generation == 0, "Local trial touched API")
	var recorded: int = trial.best.duration
	var splits: PackedInt32Array = drive.car.lap.last_splits
	check(splits.size() == 3 and splits[2] == recorded, "Finished time is not sum of splits")
	if not recorded:
		return
	check(absf(trial.best.times.size() - recorded * .030) < 3., "Wrong sample rate")
	await capture("first-best")
	await review("first")
	print("First lap • ", recorded, " ms • splits ", splits, " • samples ", trial.best.times.size())
	await choose("restart")
	check(
		not drive.started and drive.paused and trial.reference_ms == recorded, "Next trial target"
	)
	await choose("braking_help/1")
	check(trial.best.duration == 0 and not trial.reference_ms, "Mixed different settings")
	await choose("braking_help/2")
	check(trial.best.duration == recorded and trial.target == splits, "Did not reload saved best")
	await capture("saved-best")
	await start()
	reach(24.)
	check(trial.ghost.visible and absf(trial.gap_ms) < 6., "Mismatched ghost at equal speed")
	check(is_equal_approx(trial.fade, 1.), "Overlap painted the ghost over the driver")
	await capture("exact-match")
	press(KEY_L)
	press(KEY_L, false)
	steps(2)
	check(not trial.ghost.visible and is_finite(trial.gap_ms), "Hidden ghost disabled delta")
	await choose("reference")
	if drive.track.id == V.MONACO:
		# There is room to change line uphill after Sainte Dévote.
		reach(300.)
	press(KEY_S)
	steps(21)
	check(
		drive.car.manual_brake and drive.car.throttle == 0. and drive.controls.lever_demand == 1.,
		"Keyboard pedal interlock"
	)
	await capture("power-cut")
	press(KEY_S, false)
	steps(26)
	check(
		drive.car.returning_power and drive.car.throttle > 0. and drive.car.throttle < .7,
		"No progressive return"
	)
	await capture("power-return")
	press(KEY_D)
	steps(74)
	press(KEY_D, false)
	check(
		drive.car.lateral > 2. and trial.ghost.visible and trial.gap_ms > 50.,
		"No choice of line or comparison"
	)
	check(trial.fade < 1., "Ghost did not return after separation")
	await capture("best-chase")
	steps(60 * 180)
	press(KEY_W, false)
	drive.update(0.)
	check(trial.finished and trial.valid and not trial.personal_best, "Replaced faster lap")
	check(trial.best.duration == recorded, "Lost previous time")
	await capture("slower")
	await review("local")
	await choose("restart")
	await start()
	var miss: Array = MISSED.get(drive.track.id, [])
	if not miss:
		var section: Dictionary = drive.track.sections[1]
		miss = [1, section.name, roundi((section.start + section.finish) * .5)]
	reach(miss[2])
	check(drive.car.station < miss[2] + 3., "Wrong invalidation station")
	drive.car.lap.invalidate()
	steps(3)
	check(trial.fault_name() == miss[1], "First invalid section was not remembered")
	press(KEY_P)
	press(KEY_P, false)
	check(
		drive.paused and drive.choosing and drive.selected_corner == miss[0],
		"Wrong corner after miss"
	)
	await capture("missed-section")
	press(KEY_ESCAPE)
	press(KEY_ESCAPE, false)
	check(drive.paused and not drive.choosing and drive.trial == trial, "Abandoned invalid attempt")
	press(KEY_W, false)
	drive.update(0.)
	await capture("missed-paused")
	await choose("pause")
	press(KEY_W)
	steps(60 * 150)
	press(KEY_W, false)
	drive.update(0.)
	check(trial.finished and not trial.valid and not trial.personal_best, "Scored invalid lap")
	check(trial.best.duration == recorded, "Invalidated the previous best")
	check(trial.sections.is_empty(), "Scored corners from an invalid lap")
	check(trial.fault_name() == miss[1], "Finish lost the first invalid section")
	await capture("invalid")
	press(KEY_ENTER)
	press(KEY_ENTER, false)
	check(not drive.started and drive.paused and not trial.finished, "Result restart")
	check(trial.fault_section < 0, "Fault carried over to next lap")
	await start()
	steps(200)
	press(KEY_R)
	press(KEY_R, false)
	press(KEY_W, false)
	drive.update(0.)
	check(drive.paused and not drive.started and not drive.car.lap.number, "R did not reset")
	check(
		trial.countdown == 3. and not trial.ghost.visible and trial.best.duration == recorded,
		"Restart retained active ghost"
	)
	check(api.generation == 0, "API used for offline record")
	test_storage()


func test_storage():
	var cache = trial.best
	var copy = trial.Trace.new()
	var length: int = drive.track.length
	check(not copy.read_best(trial.path(), "unknown-layout", length), "Accepted different handling")
	check(
		not copy.read_best(trial.path(), trial.key, length + 1), "Accepted different lap distance"
	)
	check(copy.read_best(trial.path(), trial.key, length), "Failed to load exact match")
	check(
		copy.poses == cache.poses and copy.times == cache.times and copy.stations == cache.stations,
		"Trace not preserved"
	)
	var corrupt: String = trial.path() + ".bad"
	files.append(corrupt)
	copy.poses[32] = Vector3(NAN, 0, 0)
	copy.save_best(corrupt, trial.key)
	check(
		not copy.read_best(corrupt, trial.key, length) and not copy.duration,
		"Accepted nonfinite pose"
	)
	copy.times = PackedInt32Array([10, 5000, 5110])
	copy.stations = PackedFloat32Array([5., 500., 510.])
	check(copy.time_at(1.) == -1. and copy.time_at(511.) == -1., "Extrapolated timing")
	check(
		copy.time_at(300., 250.) == -1. and copy.time_at(505., 250.) == 5055.,
		"Bridged gap or lost safe interpolation"
	)
