extends SceneTree
## Offline Drive integration checks. No child process, USB or network.
const Venues = preload("res://venues.gd")
const Surface = preload("res://drive/surface.gd")
const Force = preload("force.gd")
var failures := 0


func _initialize():
	exercise.call_deferred()


func expect(ok: bool, label: String):
	if not ok:
		failures += 1
		push_error(label)


func check_practice(track):
	var control := preload("res://drive/car.gd").new(track)
	var measured := preload("res://drive/car.gd").new(track)
	measured.monitor_practice()
	for car in [control, measured]:
		car.flying_start()
	# Include braking, slip and varying render intervals. Even a worn, hot
	# practice set must never be fed back into the physics or trial clock.
	for i in 300:
		if i == 150:
			measured.practice_set.wear = .94
			measured.practice_set.temperature = 126.
		var command := Vector3(.2 * sin(i * .15), .9, .5 if i % 70 < 15 else 0.)
		var dt := 1. / (60. if i % 2 else 45.)
		control.advance(dt, command)
		measured.advance(dt, command)
		expect(
			measured.position == control.position and measured.speed == control.speed
			and measured.heading == control.heading and measured.gear == control.gear
			and measured.lap.elapsed == control.lap.elapsed and measured.tyres.condition == 1.,
			"Practice telemetry changed handling or timing"
		)
	expect(measured.practice_set.wear >= .94, "Practice set retained wear")
	measured.restart()
	expect(measured.practice_set.wear == 0., "Solo restart gives fresh tyres")
	measured.practice_set.wear = .82
	measured.flying_start()
	expect(measured.practice_set.wear == 0., "New flying start gives fresh tyres")


func exercise():
	var viewer = load("res://main.tscn").instantiate()
	root.add_child(viewer)
	viewer.set_process(false)
	var d = viewer.drive
	check_practice(d.track)
	d.sound.muted = true
	d.controls.file = ""
	d.controls.select(-1)
	var usb = load("res://sf1000/usb.gd").new()
	d.resume()
	for i in 150:
		d.advance(1. / 60., Vector3(0, 1, 0), false)
	var p: PackedByteArray = usb.packets(d)[0]
	expect(p.size() == 80 and p.slice(0, 4).get_string_from_ascii() == "DRV2", "header")
	expect(p[4] == 48 + d.car.gear and d.car.gear > 1, "automatic shift")
	expect(p.decode_u16(8) == roundi(d.car.speed * 36.), "tenths of km/h")
	expect(p.decode_u16(10) == roundi(d.car.rpm) and p[5] in range(1, 16), "RPM and LEDs")
	expect(p[6] == 0 and p.decode_u16(16) == 0, "solo flags and position")
	expect(p.decode_u32(24) == 0, "no personal best yet")
	expect(p[60] == 2 and p.decode_s32(44) == -1, "Solo estimates a Medium set, no gaps")
	expect(p.decode_s32(64) > 0 and d.car.practice_set.wear > 0.
		and p.decode_u16(62) == (100 - d.car.practice_set.remaining) * 100, "Solo temperature and life")
	expect(d.car.tyres.condition == 1., "Practice estimate did not change grip")
	var feedback = load("res://sf1000/tools/force.gd").new()
	var check = load("res://sf1000/tools/check_force.gd")
	expect(check.hold_start(-1, 100, 16, true, true, false, 0.) == 100, "centred press")
	expect(check.hold_start(-1, 100, 16, true, true, true, 0.) == -1, "no automatic rearm")
	expect(check.hold_start(-1, 100, 16, true, true, false, .2) == -1, "must start centred")
	expect(check.hold_start(100, 200, 16, true, true, true, .2) == 100, "gentle turn")
	expect(check.hold_start(100, 200, 16, true, false, true, .2) == -1, "release")
	expect(check.hold_start(100, 200, 16, false, true, true, .2) == -1, "focus loss")
	expect(check.hold_start(100, 200, 80, true, true, true, .2) == -1, "stalled input")
	expect(check.hold_start(100, 200, 16, true, true, true, .5) == -1, "travel limit")
	expect(check.hold_start(100, 5100, 16, true, true, true, .2) == -1, "hold timeout")
	feedback.send_strengths(Vector2i(800, 0))
	expect(feedback.latest[0].decode_u16(4) == 800, "test uses live force pipe")
	feedback.send_strengths(Vector2i.ZERO)
	expect(feedback.latest[0].decode_u32(4) == 0, "release replaces pending force")
	expect(load("res://sf1000/tools/diagnose.gd").can_instantiate(), "diagnostic script")
	expect(check.bench_wave(0) == Vector2i.ZERO, "bench starts quiet")
	expect(check.bench_wave(400) == Vector2i(400, 70), "bench ramp")
	expect(check.bench_wave(1750) == Vector2i(800, 70), "bench plateau")
	expect(check.series_request(0, 900) == Vector4i(800, 0, 0, 0), "isolated spring")
	expect(check.series_request(1, 400) == Vector4i(0, 100, 0, 0), "isolated damper ramp")
	expect(check.series_request(1, 900) == Vector4i(0, 200, 0, 0), "isolated damper cap")
	expect(check.series_request(2, 900) == Vector4i(0, 0, 800, 70), "isolated sine")
	expect(check.series_request(3, 900) == Vector4i.ZERO, "series finished")
	var hit := Vector2i(800, 70)
	expect(feedback.road_feedback(Surface.Kind.KERB, 15., 1000) == hit, "kerb impact")
	expect(feedback.road_feedback(Surface.Kind.ROAD, 14., 300000) == hit, "short contact")
	expect(feedback.road_feedback(Surface.Kind.ROAD, 14., 361000) == Vector2i.ZERO, "impact expiry")
	feedback.road_feedback(Surface.Kind.KERB, 15., 500000)
	expect(feedback.road_feedback(Surface.Kind.ROAD, 0., 520000) == Vector2i.ZERO, "stationary")
	expect(feedback.road_feedback(Surface.Kind.ROAD, 15., 540000) == Vector2i.ZERO, "no replay")
	var bump := Force.surface_bump(Surface.Kind.KERB, 16.)
	expect(bump == Vector2i(800, 70), "bench matches kerb at 16 m/s")
	expect(check.hold_start(100, 2100, 16, true, true, true, 0., 2000) == -1, "rumble timeout")
	feedback.send_strengths(Vector2i.ZERO, bump)
	var request: PackedByteArray = feedback.latest[0]
	expect(request.size() == 12 and request.slice(0, 4).get_string_from_ascii() == "FFB2", "force record")
	expect(request.decode_u16(8) == 800 and request.decode_u16(10) == 70, "sine amplitude and period")
	feedback.send_strengths(Vector2i.ZERO)
	expect(feedback.latest[0].decode_u64(4) == 0, "release clears vibration")
	for ground in range(Surface.Kind.GRAVEL + 1):
		expect(Force.surface_bump(ground, 2.) == Vector2i.ZERO, "no vibration at rest")
		for speed in [4., 16., 60., 100.]:
			var wave := Force.surface_bump(ground, speed)
			if ground == Surface.Kind.ROAD:
				expect(wave == Vector2i.ZERO, "quiet road")
			else:
				expect(wave.x in range(1, 801) and wave.y in range(50, 81), "bounded vibration")
	var tyres = preload("res://drive/tyres.gd").new()
	if d.track.id == Venues.MONACO:
		var axis: Vector2 = d.track.direction(166)
		for lateral in [0., 3.6, 0.]:
			var point: Vector2 = d.track.point(166) + Vector2(-axis.y, axis.x) * lateral
			tyres.sample(d.track, 166, point, axis, lateral)
			var wave := Force.surface_bump(tyres.kind, 16.)
			expect(wave == (bump if lateral else Vector2i.ZERO), "Sainte Devote kerb entry and exit")
	elif d.track.id == Venues.MONZA:
		var edge: float = d.track.widths[2510]
		for lateral in [0., edge, -edge - 4.8, 0.]:
			var axis: Vector2 = d.track.direction(2510)
			var point: Vector2 = d.track.point(2510) + Vector2(-axis.y, axis.x) * lateral
			tyres.sample(d.track, 2510, point, axis, lateral)
			var wave := Force.surface_bump(tyres.kind, 16.)
			if lateral == edge:
				expect(not tyres.outside and wave == bump, "one side on Lesmo kerb")
			elif lateral < 0.:
				expect(tyres.outside and wave == Vector2i(720, 56), "Lesmo gravel")
			else:
				expect(wave == Vector2i.ZERO, "back on road")
	var normal: Vector2i = feedback.coefficients(d.car, 1.)
	expect(normal.x > 0 and normal.x <= 800 and normal.y in range(1, 201), "bounded force")
	var previous_slip: float = d.car.tyres.understeer
	d.car.tyres.understeer = 1.
	expect(feedback.coefficients(d.car, 1.).x < normal.x, "understeer lightens wheel")
	d.car.tyres.understeer = previous_slip
	var wifi = load("res://sf1000/display.gd").new()
	expect(wifi.packets(d).size() == 5, "Wi-Fi batch preserved")
	expect(wifi.displayed_set(d) == d.car.practice_set, "Solo uses the practice estimate")
	expect(wifi.displayed_set({"interactive": null, "gp": true, "car": d.car}) == null,
		"Recorded GP never inherits a practice estimate")
	expect(wifi.displayed_set({"interactive": null, "car": {}}) == null,
		"Older companion has no simulated set")
	d.pause()
	d.change_mode("interactive")
	d.resume()
	for i in 430:
		d.update(1. / 60.)
	for i in 90:
		d.advance(1. / 60., Vector3(0, 1, 0), false)
	expect(not d.paused and d.interactive != null, "Interactive driving")
	usb.best = 87.123
	p = usb.packets(d)[0]
	expect(p.decode_u16(16) == d.event_race.board.position, "position")
	expect(p.decode_u16(14) == d.car.lap.number, "lap")
	expect(p.decode_u32(20) == roundi(d.car.lap.elapsed * 1000.), "elapsed time")
	expect(p.decode_u32(24) == 87123, "personal best")
	var board = d.event_race.board
	expect(p.decode_u16(18) == board.order.size() and p.decode_u16(28) == board.distance, "race counts")
	var stint = d.interactive.sim.player.stint
	expect(d.car.practice_set == null and wifi.displayed_set(d) == stint, "Only the real game stint")
	expect(p[60] == 2 and p.decode_u16(62) == (100 - stint.remaining) * 100, "medium life")
	expect(p.decode_s32(64) == roundi(1000. * stint.temperature), "tyre temperature")
	expect(p.decode_u16(56) > 0 and p.decode_u16(58) == 0, "pedals")
	var ctrl = d.interactive.sim.control
	ctrl.blue = "test"
	ctrl.phase = ctrl.Phase.GREEN
	expect(usb.packets(d)[0][6] == 3, "blue")
	ctrl.phase = ctrl.Phase.YELLOW
	ctrl.site = d.car.station
	expect(usb.packets(d)[0][6] == 1, "local yellow takes priority over blue")
	ctrl.phase = ctrl.Phase.RED
	expect(usb.packets(d)[0][6] == 2, "red")
	ctrl.blue = ""
	ctrl.phase = ctrl.Phase.GREEN
	expect(usb.packets(d)[0][6] == 0, "green clears flags")
	expect(not viewer.race.api.active, "offline")
	var lap = d.car.lap
	usb.best_splits = PackedInt32Array([30000, 60000, 90000])
	lap.valid = true
	lap.splits = PackedInt32Array([30050, 59950])
	p = usb.packets(d)[0]
	expect(p.decode_s16(72) == 50 and p.decode_s16(74) == -100, "sector deltas")
	lap.last_splits = PackedInt32Array([30050, 59950, 89800])
	lap.last_valid = true
	lap.splits.clear()
	lap.number += 1
	usb.frame += 1
	usb.best_splits = lap.last_splits.duplicate()
	p = usb.packets(d)[0]
	expect(p[71] == 2 and p.decode_s16(76) == -150, "final sector against previous best")
	var front = board.order[0]
	var back = board.order[1]
	front.progress = 41.
	back.progress = 36.
	usb.gaps(null, 0., 3000.)
	var timing := {"order": [front, back], "position": 2, "player": back}
	usb.gaps(timing, 0., 3000.)
	front.progress += 10.
	back.progress += 10.
	usb.gaps(timing, .1, 3000.)
	front.progress += 10.
	back.progress += 10.
	expect(usb.gaps(timing, .2, 3000.).x == 50, "gap at a common line")
	expect(usb.gaps(timing, 0., 3000.).x == -1, "reset drops stale gaps")
	d.pause()
	d.change_mode("trial")
	expect(d.trial != null and d.interactive == null, "left the Interactive tyre stint")
	p = usb.packets(d)[0]
	expect(p[60] == 2 and p.decode_u16(62) == 0 and p.decode_s32(64) == 94000,
		"Time Trial starts a new Medium estimate, never the previous race set")
	expect(not viewer.race.api.active, "local trial stays offline")
	d.close()
	await create_timer(.12).timeout
	viewer.queue_free()
	await process_frame
	print("Drive USB checks: ", failures, " failures")
	quit(int(failures > 0))
