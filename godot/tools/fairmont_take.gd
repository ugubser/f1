extends SceneTree
## Offline art reference. Sample the same authenticated Monaco view as the viewer.
## Store only #16's scene transforms in the caller's temporary work directory.


func _initialize():
	run.call_deferred()


func run():
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		push_error("Supply the temporary output file after --")
		quit(1)
		return
	if not OS.get_environment("F1_API_URL").begins_with("http://127.0.0.1:"):
		push_error("Run this offline converter against a loopback replay API.")
		quit(1)
		return
	var viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.act("race")
	var race = viewer.race
	var api = race.api
	var deadline := Time.get_ticks_msec() + 90000
	while not api.loaded or race.first_load or api.busy or race.screens.pending or race.time < 0:
		if api.error or Time.get_ticks_msec() > deadline:
			await race.stop()
			quit(1)
			return
		await process_frame
	var start := int(race.motion.state.playback.start)
	var frames := []
	for frame in 97:
		var t := start + 40000 + roundi(frame * 1000.0 / 24.0)
		# REST can return before the new epoch's coordinates arrive on the socket.
		if frame % 24 == 0 or race.motion.coverage < t:
			await api.command({"action": "seek", "time": t})
			while race.motion.coverage < t and not api.error and Time.get_ticks_msec() < deadline:
				await process_frame
		if api.error or race.motion.coverage < t:
			break
		var points: Array = race.motion.points.get(16, [])
		if points.is_empty() or points.back()[0] < t:
			break
		var sample: Dictionary = race.motion.sample(16, t)
		if sample.is_empty() or sample.stale:
			break
		if frame == 48:
			var tire = race.motion.cars[16].tire
			if tire == null or tire.compound != "HARD":
				push_error("Check the compound before painting the sidewall.")
				break
		var pose: Transform3D = race.road.pose(sample.xy, sample.lateral)
		if pose == Transform3D.IDENTITY or not pose.is_finite():
			break
		var row := []
		for v in [pose.basis.x, pose.basis.y, pose.basis.z, pose.origin]:
			row.append([v.x, v.y, v.z])
		frames.append(row)
	await race.stop()
	if frames.size() != 97:
		push_error("Incomplete take at frame %d" % frames.size())
		quit(1)
		return
	var file := FileAccess.open(args[0], FileAccess.WRITE)
	if not file:
		push_error("Unable to write the temporary take.")
		quit(1)
		return
	file.store_string(JSON.stringify(frames))
	file.close()
	quit()
