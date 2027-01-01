extends SceneTree
## Full client, offline mode switches, camera/mirror, contact, flag and cleanup.
## --film plays selected sections at 60 fps. All inputs live outside the app.
const Event = preload("res://drive/racing/event.gd")
const Contact = preload("res://drive/racing/contact.gd")
var viewer
var drive
var event: Event
var failures := 0
var checks := 0
var capture := OS.get_environment("F1_GP_CAPTURE")
var movie := "--film" in OS.get_cmdline_user_args()


func _initialize():
	run.call_deferred()


func check(ok: bool, reason: String):
	checks += 1
	if not ok:
		push_error(reason)
		failures += 1


func choose(id: String):
	if not capture:
		drive.action(id)
		return
	await RenderingServer.frame_post_draw
	check(drive.panel.buttons.has(id), "Unavailable control " + id)
	if not drive.panel.buttons.has(id):
		return
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	# Synthetic clicks skip the desktop window activation that accompanies
	# a real click. Keep the production focus guard in place.
	drive._notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
	click.position = drive.panel.buttons[id].get_center()
	click.pressed = true
	viewer._unhandled_input(click)
	click.pressed = false
	viewer._unhandled_input(click)


func key(code: Key, down := true, shift := false):
	var press := InputEventKey.new()
	press.keycode = code
	press.pressed = down
	press.shift_pressed = shift
	viewer._unhandled_input(press)


func show(label: String, seconds := 0.):
	drive.panel.queue_redraw()
	if movie:
		for i in roundi(seconds * 60.):
			await process_frame
	elif capture:
		await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		check(frame.save_png(capture.path_join(label + ".png")) == OK, "Capture " + label)


func open_single():
	# Explicitly request the original one-lap test distance.
	await choose("start/single" if drive.menu.opened else "single_race")
	await choose("start/distance")
	await choose("start/pick/0")
	await choose("start/grid")
	if drive.menu.page == "confirm":
		await choose("start/end")


func setup():
	await show("menu")
	await open_single()
	event = drive.interactive
	check(event and drive.paused and not drive.started, "Interactive setup")
	check(not drive.gp and not viewer.race.api.active, "Recording opened from Interactive")
	check(viewer.race.models.is_empty(), "Interactive models entered the replay")
	check(event.paint.count == 20, "Starting grid missing")
	check(event.board.position == 4 and event.board.order[3].number == 16, "P4")
	check(event.models.size() == 19 and not event.models.has(16), "Player duplicated")
	check(event.nearby.size() > 2 and event.dots.size() == 19, "No field for audio or map")
	check(event.models[55].mesh == drive.model.mesh, "Wrong Ferrari")
	check(event.models[4].mesh != drive.model.mesh, "McLaren has wrong bodywork")
	check(event.sim.course.level == 0 and event.board.distance == 1, "One-lap setup")
	await show("interactive", 1.8)
	await choose("distance/53")
	await choose("pace/2")
	check(event.sim.course.level == 2 and event.board.distance == 53, "Full-race selection")
	await show("full")
	await choose("distance/3")
	await choose("pace/1")
	check(event.sim.course.level == 1 and event.board.distance == 3, "Three laps")
	await choose("distance/1")
	await choose("pace/0")
	if movie:
		await show("ready", .45)
	await choose("views")
	await choose("onboard")
	await show("cockpit", 1.4)
	key(KEY_Q)
	await show("held-rear", 1.)
	key(KEY_Q, false)
	await choose("mirror/2")
	await show("split-grid", 1.1)
	await choose("chase")
	await choose("mirror/1")
	await choose("views")
	check(event.countdown == event.LIGHTS and event.sim.time == 0., "Preview launched the field")


func lights(film: bool):
	var distance := event.board.distance
	var level := event.sim.course.level
	await choose("pause")
	check(not drive.paused and drive.started, "Lost neutral")
	var original: Transform3D = event.models[4].transform
	var seen := {}
	var i := 0
	while event.waiting() and i < 328:
		drive.advance(1. / 60., Vector3(0., 1., 0.), true)
		seen[event.signals.lit] = true
		if i == 288:
			await show("five-red")
		if movie and film:
			drive.panel.queue_redraw()
			await process_frame
		i += 1
	check(seen.size() == 6 and event.signals.lit == 0, "Lights out")
	check(drive.car.running_time == 0. and event.sim.tick == 0, "Jump start")
	check(original == event.models[4].transform, "Rival moved before lights out")
	drive.action("distance/3")
	drive.action("pace/2")
	check(
		event.board.distance == distance and event.sim.course.level == level,
		"Changed a running race"
	)


func pause_and_restore():
	var frozen := event.sim.time
	var first: Transform3D = event.models[4].transform
	var body: Transform3D = drive.model.transform
	key(KEY_ESCAPE)
	check(drive.paused and not drive.sound.motor.playing, "Engine still playing")
	check(event.hit.playing == false, "Contact sound still playing")
	await show("paused")
	await choose("views")
	await choose("mark/2")
	for i in 12:
		drive.update(.1)
	check(event.sim.time == frozen and event.models[4].transform == first, "Field advanced")
	await choose("views")
	check(drive.model.transform == body and drive.paused, "Teleported during preview")
	key(KEY_SPACE)
	check(not drive.paused, "Resume")
	key(KEY_L)
	check(not drive.gp and not viewer.race.api.active, "A ghost appeared in Interactive")


func race():
	await lights(true)
	var proximity := false
	var tow := false
	var rear := false
	var side := false
	var winner := 0
	var winning_time := 0
	var stripe := Vector3.ZERO
	for i in range(60 * 130):
		if i == 210 or i == 864:
			key(KEY_C)
		if i == 333 or i == 418:
			rear = not rear
			key(KEY_Q, rear)
		if i == 580 or i == 1000:
			for k in 1 if i == 580 else 2:
				key(KEY_I)
		drive.controls.value = Vector3(0., 1., 0.)
		drive.controls.lever_demand = 1.
		drive.advance(1. / 60., drive.controls.value, false)
		viewer.scenery.present(drive.car.running_time)
		if event.board.chequered_ms and not winner:
			winner = event.board.order[0].number
			winning_time = event.board.chequered_ms
			check(event.models.has(winner), "Expected a rival to take the flag")
			if event.models.has(winner):
				stripe = event.models[winner].position
				check(event.models[winner].visible, "Rival disappeared at the stripe")
				await show("flag")
		if i == 90:
			check(drive.sound.rivals.size() > 0, "No nearby engines")
			await show("start")
		if i == 370:
			await show("rear")
		if not tow and event.sim.car.wake > .35:
			tow = true
			check(event.sim.car.wake == event.sim.player.wake, "HUD and player wake differ")
			await show("tow")
		if event.alert_left or event.alert_right:
			proximity = true
			if not side:
				side = true
				await show("alongside")
		if i in [246, 550, 651, 795, 1060, 4300, 5800]:
			await show("run-%04d" % i)
		if i == 1320 and not movie:
			await pause_and_restore()
			key(KEY_H)
			await show("clean-mode")
			key(KEY_H)
		if drive.paused:
			break
		if movie and (i < 1080 or (i >= 4050 and i < 4440) or i >= 5860):
			drive.panel.queue_redraw()
			await process_frame
	check(tow, "Never caught a slipstream")
	check(proximity, "No side-by-side warning")
	check(event.finished and drive.paused and not drive.car.stopped, "No flag")
	if event.models.has(winner):
		var leader: MeshInstance3D = event.models[winner]
		check(leader.visible and stripe.distance_to(leader.position) > 60., "Stopped at the line")
		check(event.board.field[winner].end_ms == winning_time, "Winner time changed")
	var elapsed: float = drive.car.running_time
	var start_finish := event.board.player.end_ms
	for i in 180:
		if event.sim.finished:
			break
		drive.update(1. / 60.)
		if movie:
			await process_frame
	check(event.sim.finished and event.board.classified == 20, "Incomplete results")
	check(
		event.board.player.end_ms == start_finish and drive.car.running_time == elapsed,
		"Player time moved"
	)
	check(event.board.order[event.board.position - 1].code == "YOU", "Results highlight")
	check(not viewer.race.api.active and not viewer.race.models, "Classification reused API")
	await show("classified", 2.5)
	key(KEY_TAB)
	check(event.decisions, "Stewards page not available")
	await show("decisions")
	key(KEY_TAB)
	check(not event.decisions, "Classification shortcut")
	print("Interactive flag • P", event.board.position, " / 20 after ", start_finish, " ms")
	await choose("restart")
	check(not drive.started and drive.paused and event.board.position == 4, "Restart")
	check(not event.sim.contact.count and event.signals.lit == 0, "Stale contact or lights")


func contact_run():
	await choose("braking_help/1")
	await show("light", 1.)
	await lights(false)
	var saw := false
	# A slightly late start and a move to the right at Rettifilo
	# put the front tyre alongside the McLaren on the second apex.
	for i in 1100:
		var steer := .235 if i >= 450 and i < 750 else 0.
		drive.controls.value = Vector3(steer, float(i >= 27), 0.)
		drive.controls.lever_demand = drive.controls.value.y
		drive.advance(1. / 60., drive.controls.value, false)
		viewer.scenery.present(drive.car.running_time)
		if event.sim.contact.count > 0 and not saw:
			saw = true
			check(event.hit.playing or drive.car.stopped, "Missing impact audio")
			await show("contact")
		if movie and i >= 418 and i <= 927:
			drive.panel.queue_redraw()
			await process_frame
		if drive.paused:
			break
	check(saw, "Expected a close fight with Light braking")
	print("Light braking • ", event.sim.contact.count, " contacts")
	if not drive.paused:
		key(KEY_SPACE)
	var elapsed := event.sim.time
	key(KEY_R)
	check(drive.paused and event.board.recoveries == 1 and event.sim.time == elapsed, "Recovery")
	for rival in event.sim.rivals:
		check(
			Contact.overlap(event.sim.player, rival) == Vector3.ZERO,
			"Recovered onto " + rival.row.code
		)
	key(KEY_R, true, true)
	check(
		event.sim.time == 0. and event.board.recoveries == 0 and not drive.started, "Fresh restart"
	)


func impact_run():
	# Start late with Light corner assistance. The pack is already braking
	# for Rettifilo when the Ferrari reaches it at full speed.
	drive.update(1. / 60.)  # Release the held accelerator from the previous run.
	await lights(false)
	for i in 60 * 15:
		var lever := 1. if i >= 114 else 0.  # 1.9 seconds after lights out.
		drive.advance(1. / 60., Vector3(0., lever, 0.), false)
		if drive.paused:
			break
	check(drive.paused and drive.car.stopped and event.sim.contact.crash, "No severe contact")
	check(drive.reason == "Car contact" and not drive.car.lap.valid, "Wrong incident")
	check(event.sim.contact.closing_speed > 18., "Stopped for light contact")
	var elapsed := event.sim.time
	var tick := event.sim.tick
	var where: float = drive.car.station
	for i in 10:
		drive.update(.1)
	check(event.sim.tick == tick and not drive.sound.motor.playing, "Crashed race still moving")
	await show("impact")
	await choose("reset")
	check(
		drive.paused and not drive.car.stopped and not event.sim.contact.crash,
		"Could not recover a crash"
	)
	check(event.board.recoveries == 1 and event.sim.time == elapsed, "Free time on recovery")
	check(drive.car.station < where and drive.car.lap.next == 0, "Recovered beyond turn one")
	var framed: Transform3D = drive.camera.transform
	drive.views.recut()
	check(drive.camera.transform.is_equal_approx(framed), "Old chase angle survived recovery")
	check(event.sim.contact.last_time < 0. and event.sim.contact.count == 1, "Stale contact alert")
	await show("recovered")
	await choose("braking_help/2")
	await choose("pause")
	# This heavy impact deploys the safety car. Allow its slower in-lap,
	# then verify that the player actually reaches the original stripe.
	var controlled := false
	for i in 8 * 195:
		drive.advance(.125, Vector3.UP, false)
		controlled = controlled or event.sim.control.convoy
		if drive.paused:
			break
	check(controlled and not event.sim.control.convoy, "No release after crash")
	check(event.finished and event.board.invalid_laps == 1, "Unclassified after recovery")
	check(event.board.player.end_ms > 105000, "Recovery improved time")
	print(
		(
			"Crash at %.3f s • recovered • invalid lap counted at %d ms"
			% [elapsed, event.board.player.end_ms]
		)
	)
	key(KEY_R, true, true)


func service_run():
	await choose("distance/53")
	await choose("pause")
	for i in 330:
		drive.advance(1. / 60., Vector3.ZERO, false)
		if not event.waiting():
			break
	check(not event.waiting() and event.board.distance == 53, "Full-distance launch")
	if event.waiting():
		return
	var hul := event.sim.rivals[8]
	check(hul.number == 27 and hul.compound == "MEDIUM", "First scheduled stop")
	var labels := []
	for i in 8 * 640:
		event.sim.advance(.125, Vector3.UP, false)
		if drive.car.stopped:
			break
		if not hul.row.pit and not hul.visits:
			continue
		var state := "entry"
		if hul.stopped:
			state = "service"
		elif hul.stop_index:
			state = "merge"
		elif hul.visits:
			state = "released"
		if state in labels:
			continue
		labels.append(state)
		event.present()
		drive.present()
		var model: MeshInstance3D = event.models[27]
		check(model.visible and model.transform.is_equal_approx(hul.pose(drive.track)), "Pit pose")
		var tyre: Color = model.material_override.get_shader_parameter("compound")
		check(tyre == event.TYRES[hul.compound], "Pit tyre marking")
		for wheel in ["FrontL", "FrontR", "RearL", "RearR"]:
			var mesh: MeshInstance3D = model.get_node(wheel + "/" + wheel)
			check(mesh.material_override.get_shader_parameter("compound") == tyre, "Stale " + wheel)
		if state == "service":
			check(hul.speed == 0. and hul.compound == "MEDIUM", "Medium at bay")
			await show("pit-board")
		if state == "released":
			check(hul.compound == "HARD" and hul.speed > 0., "Hard at release")
		if capture:
			# Inspection camera only. The driver and field retain the same poses.
			drive.panel.hide()
			drive.camera.fov = 44.
			drive.camera.position = model.transform * Vector3(6., 3.5, -7.)
			drive.camera.look_at(model.position + Vector3.UP * .5)
			await show("pit-" + state)
			drive.panel.show()
		if state == "merge":
			break
	check(labels == ["entry", "service", "released", "merge"], "Incomplete pit sequence")
	check(hul.visits == 1 and not hul.row.pit and hul.row.laps == 5, "Lost pit crossing")
	check(not viewer.race.api.active, "Full distance opened a recording")
	key(KEY_R, true, true)


func leave():
	var previous = event.models[4]
	var lights_node = event.signals
	await choose("solo")
	check(
		not is_instance_valid(previous) and not is_instance_valid(lights_node), "Left game assets"
	)
	check(not drive.interactive and not drive.sound.rivals, "Field audio leaked")
	check(
		drive.track.vehicle.axles.size() == 1 and drive.track.vehicle.projections.size() == 1,
		"Leaked wheels"
	)
	for i in 3:
		drive.action("interactive")
		drive.action("trial")
		drive.action("solo")
	check(not viewer.race.api.active and not drive.trial and not drive.gp, "Offline trial switch")
	check(drive.track.vehicle.axles.size() == 1, "Repeated switches kept models")
	viewer.open_session(-1)
	await process_frame
	check(not viewer.drive and viewer.hud.visible, "Failed to return to Tour")


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.set_quality(3)
	viewer.open_drive()
	drive = viewer.drive
	drive.controls.select(-1)
	await process_frame
	await setup()
	await race()
	await contact_run()
	if not movie:
		await impact_run()
		if "--pit" in OS.get_cmdline_user_args():
			await service_run()
	await leave()
	viewer.queue_free()
	await process_frame
	print("Interactive session • ", checks, " checks • failures = ", failures)
	quit(int(failures > 0))
