extends SceneTree
## Use node godot/tests/replay.mjs. Never run integration checks against production.
var viewer
var race
var api
var failures := 0
var preferences := "user://test-%d.cfg" % OS.get_process_id()


func _initialize():
	run.call_deferred()


func check(value: bool, reason: String):
	if not value:
		push_error(reason)
		failures += 1


func wait_for_state(timeout := 10000, require_car := true):
	var deadline := Time.get_ticks_msec() + timeout
	await process_frame
	while (
		not api.loaded
		or race.first_load
		or api.busy
		or (race.native and race.screens.pending)
		or race.time < 0
		or (require_car and race.shown == 0)
		or api.motion.coverage < 0
		or race.previous_sequence != api.motion.state.sequence
	):
		if api.error or Time.get_ticks_msec() > deadline:
			push_error("Replay %d unavailable during integration checks: %s %s" % [
				api.race_id, api.status, api.error
			])
			quit(1)
			await process_frame
			return
		await process_frame


func check_tv_pane():
	var screens = viewer.screens
	var first: Transform3D = screens.cameras[0].transform
	var original: String = screens.modes[1]
	viewer.activate(1)
	await wait_for_state()
	viewer.hud.menu.camera_action("mode/pod")
	await wait_for_state()
	var saved := ConfigFile.new()
	check(
		(
			race.mode() == "pod"
			and saved.load(preferences) == OK
			and saved.get_value("1", "mode", "") == "pod"
			and api.motion.state.settings.cameras[1].mode == "onboard"
			and is_equal_approx(screens.cameras[1].near, .134)
		),
		"Second pane lost its local TV camera"
	)
	var key := InputEventKey.new()
	key.pressed = true
	key.keycode = KEY_C
	key.shift_pressed = true
	viewer._unhandled_input(key)
	await wait_for_state()
	check(
		(
			race.mode() == "onboard"
			and is_equal_approx(screens.cameras[1].near, .07)
			and screens.cameras[0].transform.is_equal_approx(first)
		),
		"Shift+C affected the wrong pane"
	)
	viewer.hud.menu.camera_action("mode/" + original)
	await wait_for_state()
	viewer.activate(0)
	await wait_for_state()


func run():
	if not OS.get_environment("F1_API_URL").begins_with("http://127.0.0.1:"):
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = preferences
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
	check(not race.starting_grid.paint, "Invented Monaco grid without a standing start")
	var first: Vector3 = race.models[16].position
	# Probe directly so a missing road cannot silently use the plane fallback.
	var misses := 0
	for index in range(race.road.line.size()):
		var a: Vector3 = race.road.line[index]
		var b: Vector3 = race.road.line[race.road.shift(index, 1)]
		if a == b:
			continue
		var side := (b - a).cross(Vector3.UP).normalized()
		for tire in [-0.83, 0.83]:
			var center: Vector3 = a.lerp(b, 0.5) + side * tire + Vector3.UP * 0.392
			var gap: float = race.vehicle.surface_distance(center, Vector3.DOWN)
			if gap < 0.2 or gap > 0.55:
				misses += 1
	check(misses == 0, "Missing road contact at %d wheel samples" % misses)
	var wheel_state := []
	var left = race.models[16].get_node("FrontL")
	var right = race.models[16].get_node("FrontR")
	var rear = race.models[16].get_node("RearL")
	check(
		left.get_child(0).mesh == race.models[55].get_node("FrontL/FrontL").mesh,
		"Unshared Ferrari wheel"
	)
	check(
		(
			left.get_child(0).material_override
			!= race.models[55].get_node("FrontL/FrontL").material_override
		),
		"Ferrari wheel paint shared"
	)
	check(first.distance_to(Vector3(-450.51, 2.73, 520.50)) < 0.2, "Pit lane registration")
	for t in [15, 42, 60, 600]:
		api.command({"action": "seek", "time": roundi(base + t * 1000)})
		await wait_for_state()
		check(absf(race.time - base - t * 1000) < 0.1, "Unexpected seek time")
		check(is_equal_approx(viewer.scenery.seconds, float(t)), "Scenery drift on seek")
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
				left.rotation.y > right.rotation.y and right.rotation.y > 0.1,
				"Expected left lock at Turn 6"
			)
			check(is_zero_approx(rear.rotation.y), "Rear upright steers")
			check(
				(
					left.position.y > 0.24
					and left.position.y < 0.44
					and not is_equal_approx(left.position.y, 0.316)
				),
				"Missing road fit"
			)
			check(
				left.get_child(0).material_override.get_shader_parameter("compound") == Color.WHITE,
				"Hard compound"
			)
			for pivot in [left, right, rear]:
				wheel_state.append(
					[
						pivot.transform,
						pivot.get_child(0).material_override.get_shader_parameter("spin")
					]
				)
			check(
				race.models[16].position.distance_to(viewer.path[1208]) < 20,
				"Wrong hairpin alignment"
			)
	check(
		left.get_child(0).material_override.get_shader_parameter("spin") != wheel_state[0][1],
		"Static wheel"
	)
	var sf24 = race.models[16]
	check(sf24.mesh == race.models[55].mesh, "Different meshes for the two SF-24s")
	check(
		sf24.material_override.get_shader_parameter("decals").get_width() == 4096,
		"Atlas resolution"
	)
	check(sf24.material_override != race.models[55].material_override, "Shared race numbers")
	viewer.act("profile_fairmont")
	await wait_for_state()
	check(
		viewer.benchmark.running and motion.state.playback.playing, "Fairmont profile did not start"
	)
	viewer.act("portrait")
	await wait_for_state()
	check(
		race.time == base + 42000 and not motion.state.playback.playing, "Portrait pause and seek"
	)
	check(
		not race.following and viewer.camera.fov == 47 and not viewer.benchmark.running,
		"Portrait camera"
	)
	check(viewer.camera.position.distance_to(sf24.position) < 9, "Missed the Ferrari")
	for i in wheel_state.size():
		var pivot = [left, right, rear][i]
		check(pivot.transform.is_equal_approx(wheel_state[i][0]), "Wheel pose drift on seek")
		check(
			pivot.get_child(0).material_override.get_shader_parameter("spin") == wheel_state[i][1],
			"Wheel phase drift on seek"
		)
	viewer.act("hairpin")
	await wait_for_state()
	check(race.time == base + 40000 and not motion.state.playback.playing, "Hairpin cue")
	var eye: Vector3 = viewer.camera.position
	for t in [40, 42, 44]:
		api.command({"action": "seek", "time": roundi(base + t * 1000)})
		await wait_for_state()
		var aim: Vector3 = sf24.transform * Vector3(0, 0.43, 0)
		check(
			(
				viewer.camera.position == eye
				and -viewer.camera.basis.z.dot((aim - eye).normalized()) > 0.9999
			),
			"Lost Ferrari during hairpin pan"
		)
	viewer.act("fairmont")
	await wait_for_state()
	check(race.time == base + 44500 and not race.following, "Fairmont bookmark")
	check(not race.screens.hairpin.has(true), "Bookmark kept moving lens")
	viewer.act("camera")
	await wait_for_state()
	var stamp: float = race.time
	for mode in ["onboard", "birdseye", "chase"]:
		viewer.act("camera")
		await wait_for_state()
		check(race.mode() == mode and viewer.camera.transform.is_finite(), "Wrong driver camera")
	viewer.act("pod")
	await wait_for_state()
	check(
		(
			race.mode() == "pod"
			and motion.state.settings.cameras[0].mode == "onboard"
			and is_equal_approx(viewer.camera.near, .134)
			and race.time == stamp
		),
		"TV camera changed the clock or used an unknown API mode"
	)
	viewer.act("camera")
	await wait_for_state()
	check(race.mode() == "chase" and is_equal_approx(viewer.camera.near, .07), "TV cut leaked")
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
	viewer.act("driver/16")
	await wait_for_state()
	var screens = viewer.screens
	var clock_epoch: String = motion.state.motionEpoch
	for layout in [1, 2, 3, 4]:
		viewer.act("layout/%d" % layout)
		await wait_for_state()
		check(
			(
				screens.tiles.size() == screens.COUNTS[layout]
				and motion.state.settings.cameras.size() == screens.count()
			),
			"Camera count"
		)
		for i in screens.count():
			check(
				screens.tiles[i].has_area() and screens.ports[i].world_3d == root.world_3d,
				"World duplication"
			)
			for other in range(i):
				check(not screens.tiles[i].intersects(screens.tiles[other]), "Pane overlap")
	await check_tv_pane()
	check(motion.state.motionEpoch == clock_epoch and race.time == stamp, "Layout changed playback")
	var limit := Time.get_ticks_msec() + 7000
	while motion.telemetry.size() < 4 and Time.get_ticks_msec() < limit:
		await process_frame
	for n in [16, 81, 55, 4]:
		check(motion.telemetry.has(n), "Missing camera telemetry %d" % n)
	var first_pose: Transform3D = screens.cameras[0].transform
	var other_pose: Transform3D = screens.cameras[1].transform
	viewer.act("broadcast")
	await wait_for_state()
	await process_frame
	var shot: Transform3D = viewer.camera.transform
	var subject: Vector3 = sf24.transform * Vector3(0, 0.58, 0)
	check(screens.broadcast[0] and not screens.broadcast[1], "Broadcast changed the wrong pane")
	check(shot.origin == race.shots[race.projections[sf24].station], "Broadcast mount")
	check(-shot.basis.z.dot((subject - shot.origin).normalized()) > 0.9999, "Broadcast aim")
	check(
		screens.cameras[1].transform.is_equal_approx(other_pose), "Broadcast moved another camera"
	)
	check(
		motion.state.motionEpoch == clock_epoch and race.time == stamp, "Broadcast changed playback"
	)
	api.command({"action": "seek", "time": int(base + 57500)})
	await wait_for_state()
	await process_frame
	check(
		(
			viewer.camera.position != shot.origin
			and viewer.camera.attributes.exposure_multiplier > 1.1
		),
		"Missing tunnel cut"
	)
	api.command({"action": "seek", "time": int(stamp)})
	await wait_for_state()
	await process_frame
	check(viewer.camera.transform.is_equal_approx(shot), "Broadcast drift after rewind")
	viewer.act("broadcast")
	await process_frame
	await process_frame
	check(
		not screens.broadcast.has(true) and viewer.camera.transform.is_equal_approx(first_pose),
		"Lost chase view"
	)
	viewer.activate(1)
	viewer.act("driver/63")
	viewer.act("camera")
	await wait_for_state()
	check(
		(
			screens.drivers == [16, 63, 55, 4]
			and motion.state.settings.cameras[1].driver == 63
			and race.mode() == "birdseye"
		),
		"Independent camera changes"
	)
	viewer.select_view(0)
	viewer.orbit(Vector2(20, 0))
	var custom: Transform3D = viewer.camera.transform
	viewer.act("expand")
	await process_frame
	await process_frame
	check(
		screens.tiles[1].size.x > 1200 and not screens.tiles[0].has_area(), "Expanded wrong camera"
	)
	viewer.act("expand")
	viewer.act("tab")
	await wait_for_state()
	check(
		screens.cameras[0].transform.is_equal_approx(first_pose) and screens.fixed[1],
		"Moved another camera"
	)
	check(motion.state.geometry.points.size() > 10, "Geometry lost on PATCH")
	var epoch: String = motion.state.motionEpoch
	viewer.act("lines")
	await wait_for_state()
	check(
		not motion.state.settings.overlays.estimatedLines and motion.state.motionEpoch != epoch,
		"Lines toggle"
	)
	check(motion.state.geometry.points.size() > 10, "Geometry lost after epoch change")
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
		var scene_time: float = viewer.scenery.seconds
		check(
			is_equal_approx(scene_time, (paused - base) / 1000.),
			"Wrong scenery phase at %d×" % rate
		)
		viewer.select_view(8)
		await create_timer(0.15).timeout
		check(race.time == paused, "Position advanced during pause")
		check(viewer.scenery.seconds == scene_time, "Camera change advanced paused scenery")
		for mat in viewer.scenery.materials:
			check(
				is_equal_approx(mat.get_shader_parameter("scene_seconds"), scene_time),
				"Material clock drift"
			)
	viewer.act("scenery")
	await process_frame
	check(
		not viewer.scenery.enabled and race.time == race.previous_time,
		"Motion switch affected replay"
	)
	var id: String = api.view_path
	check(
		not api.receive({"sequence": api.sequence + 2}, Time.get_ticks_msec()),
		"Sequence gap accepted"
	)
	api.reconnect()
	check(motion.points.is_empty() and motion.state.is_empty(), "Old stream retained")
	await wait_for_state()
	check(api.view_path == id and motion.points.size() > 0, "Reconnect lost the view")
	viewer.act("sessions")
	limit = Time.get_ticks_msec() + 20000
	while viewer.hud.menu.races.is_empty() and Time.get_ticks_msec() < limit:
		await process_frame
	check(
		viewer.hud.menu.races.any(func(item): return item.session_key == 9523),
		"Missing Monaco in picker"
	)
	var menu = viewer.hud.menu
	await menu.select_filter("month", 9)
	check(
		menu.races.size() > 0 and menu.races.all(func(r): return r.date_start.substr(5, 2) == "09"),
		"Month filter"
	)
	var monza: int = menu.circuits.find_key("Monza")
	await menu.select_filter("circuit", monza)
	check(menu.races.size() == 1 and menu.races[0].session_key == 9590, "Circuit filter")
	check(api.view_path == id, "Catalog interrupted replay")
	viewer.open_session(9644)
	await wait_for_state(200000)
	check(race.circuit == 9644 and race.native and motion.state.session.key == 9644, "Vegas scene")
	check(race.shown == 20 and motion.cars.size() == 20, "Missing cars on the Vegas grid")
	check(race.models.has(30) and race.models.has(43), "Missing replacement drivers")
	check(not screens.fixed[1], "Restored Monaco camera at Vegas")
	check(not viewer.scenery.enabled, "Lost motion preference")
	var grid_hits := 0
	for n in race.models:
		var car = race.models[n]
		var station: int = race.projections[car].station
		if car.visible and (station < 150 or (station > 5850 and station < 6155)):
			grid_hits += 1
	# Number 43 has an off-grid location in the historical opening samples.
	check(grid_hits == 19, "Misaligned grid: %d cars on start straight" % grid_hits)
	check(race.markers[43].distance_to(Vector2(1603, 14326)) < 1., "Unexpected source position")
	check(race.projections[race.models[43]].station == 2399, "Moved 43 to the grid")
	check(motion.sample(63, race.time).lateral > 2.5, "Russell on the right in Vegas")
	check(motion.sample(55, race.time).lateral < -2.5, "Sainz on the left in Vegas")
	viewer.act("driver/43")
	await wait_for_state()
	check(race.target == 43, "Wrong Williams driver")
	var vegas_start: float = motion.state.playback.start
	await api.command({"action": "seek", "time": vegas_start + 6000})
	await wait_for_state()
	check(race.projections[race.models[43]].station >= 6155, "Colapinto starting from pit lane")
	await api.command({"action": "seek", "time": vegas_start + 60000})
	await wait_for_state()
	var williams = race.models[43]
	var at: int = race.projections[williams].station
	check(williams.visible and at > 1200 and at < 4800, "Wrong road projection")
	check(
		williams.get_node("RearL/RearL").material_override.get_shader_parameter("spin") != 0.,
		"Static rear wheel"
	)
	viewer.act("broadcast")
	await process_frame
	await process_frame
	check(viewer.camera.position == race.shots[at], "Wrong Vegas broadcast camera")
	for key in [9606, 9598, 9507, 9488, 9673, 9496, 9531, 9539, 9550, 9558, 9574, 9566, 9582, 9590, 11369, 11731, 9617, 9625, 9636, 9655, 9662, 9472, 9480, 9515]:
		viewer.open_session(key)
		await wait_for_state(200000)
		check(
			race.native and race.circuit == key and motion.state.session.key == key,
			"Wrong venue %d" % key
		)
		check(
			is_instance_valid(race.starting_grid.paint) == (key not in [9496, 11731]),
			"Unexpected replacement grid in %d" % key
		)
		var grid := 22 if key in [11369, 11731] else (19 if key == 9488 else 20)
		var visible: int = {11731: 21, 9636: 18}.get(key, grid)
		check(
			race.shown == visible and motion.cars.size() == grid,
			"Incomplete grid %d (%d cars)" % [key, race.shown]
		)
		for number in race.models:
			var model = race.models[number]
			if key == 9636 and number in [18, 23]:
				check(not model.visible, "São Paulo non-starter on grid")
				continue
			if key == 11731 and number == 30:
				# Lawson has an off-site position while the other cars queue in the pits.
				check(not model.visible, "Sepang has no opening location for Lawson")
				continue
			check(model.visible, "Missing driver %d at %d" % [number, key])
			var opening: int = race.projections[model].station
			var finish: int = race.road.main_size
			if key == 9488:
				# The first grid box lies 54 m before the timing line. Zhou
				# starts from the pit lane in the recorded Melbourne race.
				if number == 24:
					check(opening >= finish, "Melbourne pit starter moved onto the grid")
				else:
					check(
						opening >= 5040 and opening <= 5194,
						"Off the Melbourne grid at %d" % opening
					)
			elif key == 9515:
				if number == 14:
					check(opening >= finish, "Alonso's Imola pit start")
				else:
					check(opening in range(4, 175), "Imola grid off the straight")
				if number in [1, 4]:
					var side: float = motion.sample(number, race.time).lateral
					check(side < -2.5 if number == 1 else side > 2.5, "Imola front row")
			elif key == 9480:
				check(opening in range(46, 210), "Jeddah grid off the straight")
				if number in [1, 16]:
					var side: float = motion.sample(number, race.time).lateral
					check(side > 2.5 if number == 1 else side < -2.5, "Jeddah front row")
			elif key == 9472:
				check(opening in range(43, 212), "Sakhir grid off the straight")
				if number in [1, 16]:
					var side: float = motion.sample(number, race.time).lateral
					check(side < -2.5 if number == 1 else side > 2.5, "Bahrain front row")
			elif key == 9662:
				check(opening < 88 or opening > 5150, "Yas Marina split grid")
				if number in [4, 81]:
					var side: float = motion.sample(number, race.time).lateral
					check(side > 2.5 if number == 4 else side < -2.5, "McLaren grid sides")
			elif key == 9655:
				check(opening in range(68, 234), "Lusail grid ahead of the control line")
				if number in [63, 1]:
					var side: float = motion.sample(number, race.time).lateral
					check(side < -2.5 if number == 63 else side > 2.5, "Russell on the left")
			elif key == 9636:
				if number == 55:
					check(opening >= finish, "Sainz moved out of the pit lane in São Paulo")
				else:
					check(opening <= 43 or opening in range(finish - 115, finish), "Off the grid")
				if number in [4, 63]:
					var side: float = motion.sample(number, race.time).lateral
					check(side > 2.5 if number == 4 else side < -2.5, "Norris right of Russell")
			elif key == 9625:
				if number == 31:
					check(opening >= finish, "Ocon moved out of the Mexico pit lane")
				else:
					check(opening in range(12, 176), "Outside the Mexico City grid")
				if number in [55, 1]:
					var side: float = motion.sample(number, race.time).lateral
					check(side < -2.5 if number == 55 else side > 2.5, "Sainz on the left in Mexico")
			elif key == 9617:
				if number == 63:
					check(opening >= finish, "Russell moved out of the Austin pit lane")
				else:
					check(opening in range(106, 268), "Outside the USGP grid")
				if number in [4, 1]:
					var side: float = motion.sample(number, race.time).lateral
					check(side > 2.5 if number == 4 else side < -2.5, "Norris on the right at COTA")
			elif key == 11731:
				check(opening >= finish, "Sepang should open in the pits")
			elif key == 11369:
				if number == 87:
					check(opening >= finish, "Bearman moved from the Madrid pit lane")
				else:
					check(opening <= 164 or opening in range(finish - 7, finish), "Madrid grid")
				if number in [1, 12]:
					var side: float = motion.sample(number, race.time).lateral
					check(side < -2.5 if number == 1 else side > 2.5, "Norris must be on the left")
			elif key == 9590:
				check(opening >= 115 and opening <= 274, "Outside the Monza grid")
				if number in [4, 81]:
					var side: float = motion.sample(number, race.time).lateral
					check(side < -2.5 if number == 4 else side > 2.5, "Monza pole must be left")
			elif key == 9582:
				if number == 20:
					check(opening >= finish, "Magnussen moved onto the Dutch grid")
				else:
					check(opening >= 4050 and opening < finish, "Outside the Zandvoort grid")
				if number in [4, 1]:
					var side: float = motion.sample(number, race.time).lateral
					check(side < -2.5 if number == 4 else side > 2.5, "Dutch pole must be left")
			elif key == 9566:
				if number == 10:
					check(opening >= finish, "Gasly moved onto the Hungaroring grid")
				else:
					check(opening >= 4144 and opening < finish, "Outside the Hungaroring grid")
			elif key == 9574:
				if number in [16, 11]:
					var side: float = motion.sample(number, race.time).lateral
					check(side > 2.5 if number == 16 else side < -2.5, "Reversed Spa front row")
				check(
					opening <= 82 or finish - 91 <= opening and opening < finish,
					"Outside the La Source grid"
				)
			elif key == 9558:
				if number in [10, 11]:
					check(opening >= finish, "Silverstone pit starters on the grid")
				else:
					check(
						opening <= 92 or finish - 72 <= opening and opening < finish,
						"Outside the Hamilton Straight grid"
					)
			elif key == 9550:
				if number == 24:
					check(opening >= finish, "Zhou moved out of the Spielberg pit lane")
				else:
					check(
						opening <= 78 or finish - 75 <= opening and opening < finish,
						"Outside the Spielberg grid"
					)
			elif key == 9539:
				if number == 23:
					check(opening >= finish, "Albon moved off the Barcelona pit lane")
				else:
					check(
						opening <= 82 or finish - 82 <= opening and opening < finish,
						"Outside the Barcelona grid"
					)
			elif key == 9531:
				if number in [24, 77]:
					check(opening >= finish, "Montréal pit starter moved to grid")
				else:
					check(opening >= 4090 and opening <= 4255, "Car outside Montréal grid")
			elif key == 9507:
				check(
					opening <= 92 or finish - 70 <= opening and opening < finish,
					"Miami grid missed the split between T19 and T1"
				)
			elif key == 9673:
				if number == 2:
					check(
						opening >= finish and opening <= finish + 710, "Sargeant moved off pit lane"
					)
				else:
					check(
						opening <= 155 or finish - 30 <= opening and opening < finish,
						"Off the Shanghai grid at %d" % opening
					)
			elif key == 9496:
				if number in [3, 23]:
					check(opening > 1000 and opening < 1160, "Retired car on the restart grid")
				else:
					check(opening >= finish, "Suzuka restart should begin in the pit lane")
			elif key == 9598 and number in [31, 44]:
				check(opening >= finish, "Baku pit starter moved onto grid")
			else:
				check(
					opening < finish and mini(opening, finish - opening) < 150,
					"Incorrect grid projection %d at %d" % [number, key]
				)
		if key == 9496:
			await api.command({"action": "seek", "time": motion.state.playback.start + 219000})
			await wait_for_state()
			var sides := [0, 0]
			for n in race.models:
				var offset: float = motion.sample(n, race.time).lateral
				if n in [3, 23]:
					check(is_zero_approx(offset), "Retired car given a restart slot")
				else:
					check(absf(absf(offset) - 2.75) < .02, "Missing standing restart grid")
					sides[0 if offset < 0 else 1] += 1
			check(sides == [9, 9], "Wrong restart lanes")
		if key == 11731:
			await api.command({"action": "seek", "time": motion.state.playback.start + 388000})
			await wait_for_state()
			for n in race.models:
				var car = race.models[n]
				if n == 30:
					check(not car.visible, "Fictitious Sepang grid position")
					continue
				var station: int = race.projections[car].station
				if n in [5, 11, 18, 27, 81]:
					check(station >= race.road.main_size, "Sepang pit starter on grid")
				else:
					var offset: float = motion.sample(n, race.time).lateral
					var right_lane: bool = n in [3, 12, 1, 63, 10, 55, 31, 77, 43]
					check(absf(offset - (2.75 if right_lane else -2.75)) < .02, "Wrong Sepang grid side")
			await api.command({"action": "seek", "time": motion.state.playback.start + 395000})
			await wait_for_state()
			check(race.models[30].visible, "Lawson has not returned after the signal gap")
			var wet = race.wet_surface
			var mist = race.models[3].get_node("WheelSpray")
			var shell = race.models[3].material_override
			var trim = race.models[3].get_node("Cockpit/coaming").material_override
			check(not mist.visible, "Sepang ignored motion preference")
			check(wet.amount > .99, "Missing water on opening grid")
			for finish in [shell, trim]:
				check(finish.get_shader_parameter("body_water") > .99, "Missing wet paint")
			viewer.act("scenery")
			check(mist.visible, "No spray on moving car")
			var spray_time: float = mist.material_override.get_shader_parameter("seconds")
			check(absf(spray_time - 395.) < .002, "Spray does not follow the replay clock")
			await api.command({"action": "seek", "time": motion.state.playback.start + 1350000})
			await wait_for_state()
			check(not mist.visible and wet.amount == 0., "Wet effect did not clear")
			for finish in [shell, trim]:
				check(finish.get_shader_parameter("body_water") == 0., "Wet paint on a dry track")
			await api.command({"action": "seek", "time": motion.state.playback.start + 395000})
			await wait_for_state()
			check(
				mist.visible and mist.material_override.get_shader_parameter("seconds") == spray_time,
				"Spray drifted on rewind"
			)
			for finish in [shell, trim]:
				check(finish.get_shader_parameter("body_water") > .99, "Dry paint after rewind")
			viewer.act("scenery")
			check(not mist.visible, "Spray remained enabled")
		var driver: int = {9598: 50, 9606: 43, 9617: 30, 9625: 30, 9636: 50, 11369: 22, 11731: 3}.get(key, 4)
		viewer.act("driver/%d" % driver)
		await wait_for_state()
		await api.command({"action": "seek", "time": motion.state.playback.start + 60000})
		await wait_for_state()
		check(race.target == driver and race.models[driver].visible, "Missing car after seek")
		viewer.act("broadcast")
		await process_frame
		await process_frame
		var station: int = race.projections[race.models[driver]].station
		check(viewer.camera.position == race.shots[station], "Wrong broadcast camera %d" % key)
	viewer.open_session(9590)
	await wait_for_state(200000)
	check(race.native and race.circuit == 9590 and not screens.tiles.is_empty(), "Monza 3D switch")
	check(race.models[16].visible and race.motion.state.geometry.points.size() > 10, "Monza grid")
	viewer.act("map_only")
	await process_frame
	check(viewer.map_only and screens.tiles.is_empty(), "Map-only switch")
	viewer.act("driver/4")
	await wait_for_state()
	check(race.target == 4 and api.motion.state.settings.selectedDriver == 4, "2D selection")
	viewer.act("overlay/names")
	await wait_for_state()
	check(motion.state.settings.overlays.names, "Name overlay")
	viewer.act("turn/1")
	await wait_for_state()
	check(motion.state.settings.selectedTurn == "1", "Turn selection")
	menu.camera_action("mount_turn/1")
	await wait_for_state()
	var mount = motion.state.settings.cameras[screens.active]
	check(
		mount.mode == "trackside" and mount.position != null and not viewer.map_only, "Turn camera"
	)
	menu.camera_action("mode/orbit")
	await wait_for_state()
	check(motion.state.settings.cameras[screens.active].mode == "orbit", "Orbit camera")
	viewer.zoom(.75)
	viewer.orbit(Vector2(30., 10.))
	await process_frame
	await process_frame
	var pose: Transform3D = viewer.camera.transform
	menu.camera_action("pin")
	await wait_for_state()
	check(
		(
			motion.state.settings.cameras[screens.active].target != null
			and viewer.camera.position.distance_to(pose.origin) < .01
		),
		"Orbit pin drift"
	)
	menu.camera_action("telemetry")
	await wait_for_state()
	check(not motion.state.settings.cameras[screens.active].hud, "Per-camera telemetry")
	await api.command({"action": "seek", "time": motion.state.playback.start + 2400000})
	await wait_for_state()
	for hit in ["all", "filter/control", "filter/pit"]:
		menu.notebook_action(hit, Vector2.ZERO)
		await wait_for_state()
	check(
		(
			motion.state.events.total > 0
			and motion.state.events.items.all(func(item): return item.kind == "radio")
		),
		"Radio filter"
	)
	var clip = motion.state.events.items[0].clipId
	menu.notebook_action("clip/" + clip, Vector2.ZERO)
	await wait_for_state()
	limit = Time.get_ticks_msec() + 5000
	while not api.radio.stream and Time.get_ticks_msec() < limit:
		await process_frame
	check(api.radio.stream != null and api.radio.clip == clip, "Radio download")
	menu.camera_action("lens/1")
	await wait_for_state()
	check(
		api.radio.stream != null and motion.state.settings.selectedDriver == null,
		"Camera adjustment cleared radio"
	)
	menu.notebook_action("audio_toggle", Vector2.ZERO)
	await wait_for_state()
	await api.radio.control("seek", "", 1.5)
	await wait_for_state()
	check(api.radio.stream_paused and api.radio.last_time == 1.5, "Radio pause and seek")
	viewer.act("restart")
	await wait_for_state()
	check(
		(
			not api.radio.stream
			and motion.state.radio == null
			and race.time == motion.state.playback.start
		),
		"Rewind leaked audio"
	)
	if OS.get_environment("F1_TEST_SEASONS") == "1":
		for key in [9070, 9904, 11377, 9157, 9912, 11361, 11245, 9998, 7787, 9693, 11234, 9928, 9133, 11342, 9149, 9920, 11353]:
			viewer.open_session(key)
			await wait_for_state(240000, key != 11245)
			var count := 22 if key in [11377, 11361, 11245, 11234, 11342, 11353] else 20
			check(race.native and race.models.size() == count, "Wrong season grid for %d" % key)
			for model in race.models.values():
				check(
					not model.material_override.get_shader_parameter("neutral"),
					"Unknown livery at %d" % key
				)
			if key in [9070, 9904, 11377]:
				check(race.circuit == 9598 and viewer.venue.slug == "baku", "Wrong Caspian circuit")
				check(race.road.passing_limits.size() == 11924, "Missing Baku street widths")
				await api.command({"action": "seek", "time": motion.state.playback.start + 60000})
				await wait_for_state()
				check(race.shown >= 16, "Missing Baku field after one minute")
			if key in [9157, 9912, 11361]:
				check(race.circuit == 9590 and viewer.venue.slug == "monza", "Wrong Italian circuit")
				await api.command({"action": "seek", "time": motion.state.playback.start + 60000})
				await wait_for_state()
				check(race.shown >= 16, "Missing Monza field after one minute")
			if key in [9149, 9920, 11353]:
				check(race.circuit == 9582 and viewer.venue.slug == "zandvoort", "Wrong Dutch circuit")
				check(race.road.at_station(3703).basis.z.y < -.28, "Missing Dutch banking")
				await api.command({"action": "seek", "time": motion.state.playback.start + 60000})
				await wait_for_state()
				check(race.shown >= 16, "Missing Dutch field after one minute")
			if key in [9133, 9928, 11342]:
				var expected := "classic" if key == 9133 else "modern"
				check(race.circuit == 9566 and viewer.architecture == expected, "Wrong Hungaroring era")
			if key in [7787, 9693, 11234]:
				check(
					race.circuit == 9488 and viewer.venue.slug == "melbourne", "Registration failed"
				)
				await api.command({"action": "seek", "time": motion.state.playback.start + 60000})
				await wait_for_state()
				check(race.shown > 10, "No field at Melbourne after one minute")
			if key == 9998:
				check(race.circuit == 9673 and viewer.venue.slug == "shanghai", "Wrong 2025 survey")
				await api.command({"action": "seek", "time": motion.state.playback.start + 60000})
				await wait_for_state()
				check(race.shown >= 18, "No Shanghai field after one minute")
			if key == 11245:
				check(
					viewer.venue.slug == "shanghai" and race.road.main_size == 5448,
					"Wrong Shanghai 2026 scenery"
				)
				check(not race.starting_grid.paint, "Borrowed an earlier season's starting grid")
				check(race.road.line.size() == race.road.main_size, "Unexpected 2026 pit trace")
				check(
					race.circuit == 11245 and race.shown == 0, "Invalid Shanghai opening positions"
				)
				await api.command({"action": "seek", "time": motion.state.playback.start + 60000})
				await wait_for_state()
				check(race.shown == 18, "Wrong Shanghai field at one minute")
	# Exercise real transitions, including a return to the same circuit.
	# The local player must never replace a driver in the recorded field.
	for repeat in 2:
		viewer.act("drive")
		await process_frame
		check(viewer.drive and viewer.drive.paused and not api.active, "Drive kept the replay active")
		check(not api.view_path and motion.state.is_empty() and not race.shown, "Drive retained an API view")
		check(not viewer.get_viewport().disable_3d and not race.native, "Practice viewport disabled")
		var player: MeshInstance3D = viewer.drive.model
		check(player.visible and not player in race.models.values(), "Player in replay field")
		viewer.drive.action("race")
		await wait_for_state(200000)
		check(not viewer.drive and not is_instance_valid(player), "Player survived return to Race")
		check(race.shown == 20 and race.models[16].visible, "Recorded Ferrari missing after Drive")
		check(motion.state.session.key == 9590 and not motion.state.playback.playing, "Wrong replay after Drive")
	if OS.get_environment("F1_TEST_LIVE_FIXTURE") == "1":
		viewer.set_delay(17000)
		viewer.open_session(0)
		limit = Time.get_ticks_msec() + 5000
		while api.motion.state.is_empty() and Time.get_ticks_msec() < limit:
			await process_frame
		check(
			(
				api.live
				and not api.loaded
				and api.status == "Disconnected"
				and race.markers.is_empty()
			),
			"Joining started a live connection or retained old cars"
		)
		check(not race.starting_grid.paint, "Retained a replay grid in live mode")
		check(motion.state.settings.liveDelayMs == 17000, "Initial TV delay")
		viewer.set_delay(0)
		viewer.act("sessions")
		limit = Time.get_ticks_msec() + 5000
		while not viewer.hud.menu.live_status and Time.get_ticks_msec() < limit:
			await process_frame
		menu.email.text = "example@example.invalid"
		menu.password.text = "fixture"
		await menu.submit_login()
		check(
			menu.signed_in and menu.live_status == "disconnected" and menu.password.text.is_empty(),
			"Separate sign-in"
		)
		await menu.connect_live()
		await wait_for_state()
		check(
			api.live and not race.native and race.shown == 1 and race.target == 4,
			"Live fixture missing"
		)
		check(
			motion.state.geometry == null and motion.telemetry.is_empty(),
			"Live inherited historical geometry or telemetry"
		)
		viewer.act("delay/5")
		await create_timer(.25).timeout
		check(motion.state.playback.delayMs == 5000, "TV delay setting")
		viewer.act("drive")
		check(not api.active and not motion.cars and viewer.drive, "Drive retained the live session")
		await menu.check_live(menu.current)
		check(menu.live_status == "streaming", "Leaving a view disconnected the feed")
		viewer.drive.action("tour")
		viewer.set_delay(0)
		viewer.open_session(0)
		await wait_for_state()
		await menu.shared_action("disconnect")
		check(
			not api.active and race.shown == 0 and motion.state.is_empty(),
			"Disconnect spoiled delayed view"
		)
		await menu.shared_action("logout")
		await menu.check_live(menu.current)
		check(not menu.signed_in, "Logout")
		viewer.set_delay(13000)
	await race.stop()
	check(not api.active and race.shown == 0 and motion.cars.is_empty(), "Replay cleanup")
	viewer.queue_free()
	await process_frame
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = preferences
	root.add_child(viewer)
	screens = viewer.screens
	check(
		(
			screens.layout == 4
			and screens.active == 2
			and screens.fixed[1]
			and screens.drivers[1] == 63
		),
		"Preferences missing"
	)
	check(screens.cameras[1].transform.is_equal_approx(custom), "Lost free camera pose")
	check(not viewer.race.api.active, "Auto-connected on launch")
	check(screens.delay_ms == 13000, "Lost TV delay preference")
	check(not viewer.scenery.enabled and screens.presets[2] == 8, "Missing scenery preferences")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(preferences))
	print("Native replay checks finished, failures = ", failures)
	quit(1 if failures else 0)
