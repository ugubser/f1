extends SceneTree
## Offline review tool. Launched by record.mjs with a disposable local view.
var viewer
var race
var api


func _initialize():
	run.call_deferred()


func buffered(minimum: float) -> bool:
	var until_ms := Time.get_ticks_msec() + 180000
	await process_frame
	while (
		not api.loaded
		or race.first_load
		or api.busy
		or not race.native
		or api.motion.coverage < minimum
		or race.screens.pending
	):
		if api.error or Time.get_ticks_msec() > until_ms:
			push_error("Missing historical samples %s %s" % [api.status, api.error])
			return false
		await process_frame
	return true


func run():
	var args := OS.get_cmdline_user_args()
	if (
		not OS.get_environment("F1_API_URL").begins_with("http://127.0.0.1:")
		or args.size() != 1
		or DisplayServer.get_name() == "headless"
	):
		push_error("Run record.mjs with a graphics driver")
		quit(1)
		return
	var config: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_quality(3)
	race = viewer.race
	api = race.api
	viewer.open_session(int(config.session))
	var success := await buffered(0.)
	if (
		success
		and api.motion.state.session.key == config.session
		and not api.motion.state.playback.playing
	):
		success = await record(config, args[0].get_base_dir())
	else:
		success = false
	await race.stop()
	quit(0 if success else 1)


func record(config: Dictionary, folder: String) -> bool:
	viewer.set_process(false)
	viewer.hud.visible = false
	race.screens.suspend()
	if viewer.scenery.twilight:
		# A seek can jump from the tour sky to a different time of day.
		# Finish the reflection map in one frame so the first recorded
		# exposure is independent of the time spent buffering the replay.
		viewer.env.sky.process_mode = Sky.PROCESS_MODE_QUALITY
	root.disable_3d = false
	var camera: Camera3D = viewer.tour_camera
	camera.current = true
	Engine.max_fps = 0
	var playback: Dictionary = api.motion.state.playback
	var start: float = config.get("start", playback.start)
	# A calendar review needs one still per cut, even if the next pit visit
	# is an hour later. Use the same API samples and lenses as video.
	var stills: bool = config.get("stills", false)
	var total: int = config.shots.size() if stills else ceili(config.fps * config.duration)
	var shot := 0
	if start < playback.start or start + config.duration * 1000 > playback.end:
		push_error("Recording falls outside this session")
		return false
	for k in total:
		var seconds: float = config.shots[k][0] if stills else k / float(config.fps)
		var t := start + roundf(seconds * 1000.)
		if t > api.motion.coverage:
			await api.command({"action": "seek", "time": int(t)})
			if not await buffered(t):
				return false
		race.sample_field(t)
		while shot + 1 < config.shots.size() and seconds >= config.shots[shot + 1][0]:
			shot += 1
		var cut: Array = config.shots[shot]
		var n := int(cut[2])
		var car: MeshInstance3D = race.models.get(n)
		if not car or not car.visible or race.stale.get(n, true):
			push_error("Driver %d missing or stale at frame %d" % [n, k])
			return false
		match cut[1]:
			"fixed":
				camera.transform = Transform3D(Basis.IDENTITY, viewer.vec(cut[3])).looking_at(
					viewer.vec(cut[4])
				)
				camera.near = .09
				camera.fov = cut[5]
			"grid":
				camera.transform = viewer.presets[0].pose
				camera.fov = viewer.presets[0].fov
			"broadcast":
				race.direct(0, car)
				var lens: Camera3D = race.screens.cameras[0]
				camera.transform = lens.transform
				camera.near = lens.near
				camera.fov = lens.fov
			_:
				race.screens.modes[0] = cut[1]
				race.track(camera, car, cut[1], 0)
		if viewer.scenery.twilight:
			viewer.scenery.twilight.present(t)
		viewer.scenery.present((t - playback.start) / 1000.)
		viewer.scenery.expose(camera)
		if stills or k % int(config.fps) == 0:
			print(
				"Second ",
				int(seconds),
				" cars ",
				race.shown,
				" at ",
				race.projections[car].station,
				" camera ",
				cut[1]
			)
		if stills or k == 0:
			for j in 6:
				await process_frame
		await RenderingServer.frame_post_draw
		var file := folder.path_join("race-%05d.jpg" % k)
		if root.get_texture().get_image().save_jpg(file, .956) != OK:
			push_error("Cannot write " + file)
			return false
	print("Saved ", total, " frames.")
	return true
