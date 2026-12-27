extends SceneTree
## Drive the street circuit with normal inputs. No pose corrections, injected
## laps or network access. Also exercise a real scene change and saved ghost.
const Track = preload("res://drive/track.gd")
const V = preload("res://venues.gd")
const Car = preload("res://drive/car.gd")
const Rig = preload("res://drive/driver_camera.gd")
const Practice = preload("res://drive/corner_practice.gd")
const Surface = preload("res://drive/surface.gd")
const Lap = preload("res://drive/lap.gd")
var pilot = load(get_script().resource_path.get_base_dir().path_join("pilot.gd"))
var checks := 0
var failures := 0
var app
var track: Track
var c: Car
var snapshots := OS.get_environment("F1_GP_CAPTURE")


func _initialize():
	run.call_deferred()


func check(ok: bool, label: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(label)


func capture(label: String):
	if not snapshots:
		return
	await RenderingServer.frame_post_draw
	check(root.get_texture().get_image().save_png(snapshots.path_join(label + ".png")) == OK, label)


func run():
	app = load("res://main.tscn").instantiate()
	var path := "user://test-g52-%d.cfg" % Time.get_ticks_usec()
	app.preferences = path
	root.add_child(app)
	app.set_process(false)
	if not app.drive or app.race.circuit != V.MONACO:
		push_error("Launch the test with -- --drive Monaco")
		quit(1)
		return
	app.set_quality(3)
	var drive = app.drive
	drive.controls.select(-1)
	track = drive.track
	c = Car.new(track)
	check(track.id == V.MONACO and track.vehicle.circuit == V.MONACO, "Wrong chassis or track")
	check(track.length == 3277 and track.turns.size() == 19, "Incomplete course")
	check(track.gantry < track.length, "No signal bridge")
	await capture("setup")
	check_walls()
	check_starts()
	check_laps()
	await check_sections()
	await check_sessions()
	app.queue_free()
	await process_frame
	var dir := DirAccess.open("user://")
	for file in dir.get_files():
		if file.begins_with(path.get_file().get_basename() + "-"):
			dir.remove(file)
	print("Monaco practice • %d checks • %d failures" % [checks, failures])
	quit(int(failures > 0))


func check_walls():
	check(track.surface.kind(1211, -3.9) == Surface.Kind.KERB, "Missing hairpin kerb")
	check(track.surface.kind(1211, 3.9) == Surface.Kind.ROAD, "False outside kerb")
	check(track.surface.rise(1211, -4.41) > .08, "Fairmont wheel contact")
	check(track.surface.barrier(47, true) < 1.6, "Divider left open")
	for i in track.length:
		var axis := track.direction(i)
		var center := track.points[i]
		check(track.contact(center, axis, i, 0.) == Vector3.ZERO, "Blocked lane at %d" % i)
		for side in [-1, 1]:
			var wall := track.surface.barrier(i, side > 0)
			var p: Vector2 = center + Vector2(-axis.y, axis.x) * side * wall
			check(track.contact(p, axis, i, side * wall).z > 0., "Open wall %d/%d" % [i, side])
	for side in [-1, 1]:
		c.rolling_start(1550, 174.)
		c.heading += .55 * side
		for tick in 90:
			c.advance(Car.STEP, Vector3.UP)
			if c.stopped:
				break
		check(c.crashed and c.stopped and not c.lap.valid, "Failed tunnel impact")
		var elapsed := c.running_time
		c.recover()
		check(not c.stopped and c.running_time == elapsed and c.station == 1510, "Recovery")
		check(c.lateral == 0. and not c.speed and not c.lap.valid, "Recovery gained speed or time")


func check_starts():
	var lap := Lap.new(track.gates, track.sectors)
	lap.start_grid(true)
	lap.advance(3276.7, .2, 3277, .01, true)
	check(lap.valid and lap.number == 1 and lap.elapsed == .01, "Launch charged a lap")
	lap.advance(.2, 3276.7, 3277, .01, false)
	lap.advance(3276.7, .2, 3277, .01, true)
	check(not lap.valid and lap.number == 1, "Rocking added a lap")
	for i in track.checkpoints:
		c.spawn(i)
		check(c.pose().is_finite() and c.station == i, "Invalid recovery position")
		check(c.position.distance_to(track.point(i)) < .01, "Off-road recovery")
		check(track.recovery(i + .5) == i, "Skipped checkpoint")


func check_laps():
	var camera := Camera3D.new()
	root.add_child(camera)
	var rig := Rig.new()
	rig.track = track
	rig.settings.gap = 1200
	var matrix := "--matrix" in OS.get_cmdline_user_args()
	for level in [2, 1, 0]:
		c.assist.steering = 2 if level else 0
		c.assist.braking = level
		for bias in [0., 1., -1.] if level else [0.]:
			var best := -1
			for rate in [30, 60, 144] if matrix else [30]:
				c.flying_start()
				rig.cut()
				var clipped := 0
				var topped := 0.
				var slowest := INF
				for frame in 155 * rate:
					var command: Vector3 = Vector3(bias, 1., 0.) if level else pilot.command(c)
					c.advance(1. / rate, command)
					var s := c.station
					topped = maxf(topped, c.speed)
					if s > 1190. and s < 1230.:
						slowest = minf(slowest, c.speed)
					if rate == 30:
						rig.frame(camera, c.pose(), c.running_time, 1.6, false, s)
						var eye := camera.position
						clipped += int(eye.distance_to(track.contain_eye(eye, s)) > .08)
					if c.stopped or c.lap.number > 1:
						break
				var name := "%d Hz, brake %d, steering %.1f" % [rate, level, bias]
				check(c.lap.last_valid and c.lap.completed == 1, "Invalid lap " + name)
				check(c.lap.last_splits.size() == 3 and c.lap.sector == 1, "Sector timing " + name)
				check(topped > 55. and slowest < 17., "Speed envelope " + name)
				check(not clipped, "Chase camera outside street %d frames " % clipped + name)
				var ms := roundi(c.lap.last_time * 1000.)
				if level and best > 0:
					check(ms == best, "Physics depended on display rate " + name)
				best = ms
				print(name + " • %.3f s • Fairmont %.1f km/h" % [c.lap.last_time, slowest * 3.6])
	camera.free()


func check_sections():
	var records := {}
	var covered := []
	for i in track.sections.size():
		var p := Practice.new(i, records, track.sections)
		for turn in track.turns:
			if p.includes_turn(turn):
				covered.append(turn)
		for brake in [1, 2]:
			c.assist.steering = 2
			c.assist.braking = brake
			app.drive.controls.braking_help = brake
			p.reset(c)
			p.configure(app.drive.controls)
			for frame in 30 * 40:
				if not p.waiting(1. / 30.):
					c.advance(1. / 30., Vector3.UP, false, p)
				if p.finished:
					break
			check(p.finished and p.improved and not p.reason, "Practice " + p.section.name)
			check(p.time_ms > 0 and p.crossings[-1] == p.time_ms, "Missing practice exit")
	check(covered == track.turns and records.size() == 14, "Missed or repeated bend")
	app.drive.action("choose")
	await capture("corner-menu")
	app.drive.action("corner/2")
	check(app.drive.practice.section.name == "Fairmont", "Wrong section")
	app.drive.action("solo")


func check_sessions():
	var drive = app.drive
	drive.action("views")
	drive.action("mark/1")
	drive.action("store/0")
	check(drive.views.bookmark(0).marker.z == 1209, "Missing hairpin view")
	await capture("hairpin")
	drive.action("views")
	drive.action("trial")
	drive.action("braking_help/1")
	drive.action("pause")
	drive.action("circuit/9590")
	check(not drive.paused and app.drive == drive, "Changed circuit while driving")
	for frame in 4000:
		drive.advance(1. / 30., Vector3.UP, false)
		if drive.trial.finished:
			break
	check(drive.trial.valid and drive.trial.saved, "Missing Monaco best")
	check(drive.trial.sections.size() == 7, "Missing corner review")
	await capture("trial-finish")
	var best: int = drive.trial.best.duration
	var old: String = drive.trial.key
	drive.action("restart")
	drive.action("circuit/9590")
	await process_frame
	check(app.drive.track.id == V.MONZA and app.drive.trial, "Lost trial on switch")
	check(not app.drive.views.bookmark(0), "Monaco camera leaked")
	check(app.drive.controls.braking_help == 1, "Lost brake settings")
	check(not app.drive.trial.best.duration and app.drive.trial.key != old, "Monaco PB at Monza")
	check(app.drive.trial.key.begins_with("monza-9590-v2-"), "Changed legacy Monza keys")
	app.drive.action("circuit/9523")
	await process_frame
	drive = app.drive
	check(drive.trial.best.duration == best and best > 70000, "Lost saved Monaco ghost")
	check(drive.views.bookmark(0).marker.z == 1209, "Lost camera preset")
	drive.resume()
	for frame in 360:
		drive.advance(1. / 30., Vector3.UP, false)
	check(drive.trial.ghost.visible, "Best not visible on next run")
	drive.pause()
	drive.action("circuit/9590")
	check(app.drive == drive and drive.pending_circuit, "Stray click abandoned paused run")
	drive.action("circuit/9590")
	await process_frame
	check(app.drive.track.id == V.MONZA, "Confirmed change ignored")
	check(not app.race.api.active and not app.race.api.generation, "Offline drive opened a view")
