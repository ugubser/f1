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
# Each recovery probe, tight bend and saved camera is in local road stations.
const CASES := {
	V.MONACO:
	{
		"size": 3277,
		"turns": 19,
		"impact": 1550,
		"reset": 1510,
		"bend": 1210.,
		"min_speed": 17.,
		"corner": 2,
		"section": "Fairmont",
		"marker": 1209
	},
	V.SINGAPORE:
	{
		"size": 4864,
		"turns": 19,
		"impact": 1550,
		"reset": 1370,
		"bend": 2920.,
		"min_speed": 18.,
		"corner": 3,
		"section": "Anderson Bridge",
		"marker": 2795
	},
	V.VEGAS:
	{
		"size": 6155,
		"turns": 17,
		"impact": 1450,
		"reset": 1420,
		"bend": 3174.,
		"min_speed": 24.,
		"corner": 3,
		"section": "Sphere",
		"marker": 1512
	},
	V.MIAMI:
	{
		"size": 5350,
		"turns": 19,
		"impact": 4060,
		"reset": 4010,
		"bend": 4812.,
		"min_speed": 24.,
		"corner": 5,
		"section": "Turnpike",
		"marker": 1470
	},
	V.BAKU:
	{
		"size": 5962,
		"turns": 20,
		"impact": 2630,
		"reset": 2610,
		"bend": 2480.,
		"min_speed": 23.,
		"corner": 3,
		"section": "Castle",
		"marker": 2615
	},
}
var pilot = load(get_script().resource_path.get_base_dir().path_join("pilot.gd"))
var probe: Dictionary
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
	var path := "user://street-practice-%d.cfg" % Time.get_ticks_usec()
	app.preferences = path
	root.add_child(app)
	app.set_process(false)
	if not app.drive or app.race.circuit not in CASES:
		push_error("Launch the test with -- --drive Monaco, Singapore, Vegas, Baku or Miami")
		quit(1)
		return
	app.set_quality(3)
	var drive = app.drive
	drive.controls.select(-1)
	drive.action("start/solo")
	track = drive.track
	c = Car.new(track)
	probe = CASES[track.id]
	check(
		track.id == app.race.circuit and track.vehicle.circuit == track.id, "Wrong chassis or track"
	)
	check(track.length == probe.size and track.turns.size() == probe.turns, "Incomplete course")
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
	print("%s practice • %d checks • %d failures" % [track.event, checks, failures])
	quit(int(failures > 0))


func check_walls():
	if track.id == V.MIAMI:
		var edge := track.surface.edges[5240]
		check(absf(edge.y - 6.28) < .005 and edge.x > 6.8, "Pit divider paint")
		check(absf(track.surface.barrier(5240, true) - 7.18) < .002, "T19 pit wall")
		check(track.surface.kind(3377, -6.85) == Surface.Kind.KERB, "T14 left kerb")
		check(track.surface.kind(3398, 6.95) == Surface.Kind.KERB, "T15 right kerb")
		check(track.surface.barrier(4812, true) > 35., "Hairpin escape road")
		check(track.road.line[3377].y - track.road.line[3171].y > 2., "Turnpike ramp")
		check(track.sectors == [1775, 3642], "Timing loop registration")
	elif track.id == V.BAKU:
		var edge := track.surface.edges[262]
		check(edge.x < 2. and edge.y > 7., "Changed divider at T1")
		check(track.surface.kind(262, -edge.x - .38) == Surface.Kind.KERB, "T1 inside kerb")
		check(track.surface.kind(262, edge.x + .38) == Surface.Kind.ROAD, "T1 false kerb")
		check(track.road.line[3242].y - track.road.line[2480].y > 25., "Missing climb")
		var narrow := track.surface.barrier(2705, true) + track.surface.barrier(2705, false)
		check(absf(narrow - 7.60) < .01, "Castle width")
		for i in range(2140, 2440, 4):
			var opposite := track.project(track.point(4820), i)
			check(absf(opposite - i) <= 5., "Jumped to Neftçilər")
	elif track.id == V.VEGAS:
		# Turn 1 has an inside kerb and a wide right-hand escape road.
		# Using the first pair of deck vertices would hit a banking seam.
		var edge := track.surface.edges[300]
		check(absf(edge.x - 3.579) < .002 and absf(edge.y - 6.141) < .002, "Deck edges")
		check(track.surface.kind(300, -edge.x - .45) == Surface.Kind.KERB, "T1 kerb")
		check(track.surface.kind(300, 5.8) == Surface.Kind.ROAD, "Banking seam")
		check(track.surface.kind(300, 19.) == Surface.Kind.APRON, "Asphalt runoff")
		check(track.surface.barrier(300, true) > 24., "Plaza runoff")
		check_asymmetric_limits(300)
	elif track.id == V.SINGAPORE:
		var edge := track.surface.edges[340].x
		check(track.surface.kind(340, -edge - .45) == Surface.Kind.KERB, "Missing Sheares kerb")
		check(track.surface.kind(340, edge + .45) == Surface.Kind.ROAD, "False outside kerb")
		check(absf(track.surface.rise(340, -edge - .45) - .037) < .001, "Kerb height")
		check(track.surface.barrier(340, true) > 18., "Narrowed outside runoff")
		check(track.surface.kind(400, track.surface.edges[400].y + .1) == Surface.Kind.KERB, "T2")
		check_asymmetric_limits()
	else:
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
		c.rolling_start(probe.impact, 174.)
		c.heading += .55 * side
		for tick in 90:
			c.advance(Car.STEP, Vector3.UP)
			if c.stopped:
				break
		check(c.crashed and c.stopped and not c.lap.valid, "Failed wall impact")
		var elapsed := c.running_time
		c.recover()
		check(not c.stopped and c.running_time == elapsed and c.station == probe.reset, "Recovery")
		check(c.lateral == 0. and not c.speed and not c.lap.valid, "Recovery gained speed or time")


func check_asymmetric_limits(station := 340):
	# At Turn 1 the line sits nearer the left edge. The same
	# lateral travel crosses the paint on only one side.
	var axis := track.direction(station)
	var right := Vector2(-axis.y, axis.x)
	var edges := track.surface.edges[station]
	for offset: float in [-edges.x - 1.5, edges.x + 1.5, edges.y + .35, edges.y + 1.5]:
		var point := track.points[station] + right * offset
		c.tyres.sample(track, station, point, axis, offset)
		var off := offset < 0. or offset > edges.y + 1.
		check(c.tyres.outside == off, "Incorrect track limits at %.2f m" % offset)
		if offset > 0.:
			check(not track.contact(point, axis, station, offset).z, "Runoff blocked by inner wall")


func check_starts():
	var lap := Lap.new(track.gates, track.sectors)
	lap.start_grid(true)
	lap.advance(track.length - .3, .2, track.length, .01, true)
	check(lap.valid and lap.number == 1 and lap.elapsed == .01, "Launch charged a lap")
	lap.advance(.2, track.length - .3, track.length, .01, false)
	lap.advance(track.length - .3, .2, track.length, .01, true)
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
	var hairpin: float = probe.bend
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
					if absf(s - hairpin) < 20.:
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
				check(
					(
						topped > (78. if track.id in [V.VEGAS, V.BAKU, V.MIAMI] else 55.)
						and slowest < probe.min_speed
					),
					"Speed envelope " + name
				)
				check(not clipped, "Chase camera outside street %d frames " % clipped + name)
				var ms := roundi(c.lap.last_time * 1000.)
				if level and best > 0:
					check(ms == best, "Physics depended on display rate " + name)
				best = ms
				print(name + " • %.3f s • hairpin %.1f km/h" % [c.lap.last_time, slowest * 3.6])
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
	app.drive.action("corner/%d" % probe.corner)
	check(app.drive.practice.section.name == probe.section, "Wrong section")
	app.drive.action("solo")


func check_sessions():
	var drive = app.drive
	var marker: int = probe.marker
	drive.action("views")
	drive.action("mark/1")
	drive.action("store/0")
	check(drive.views.bookmark(0).marker.z == marker, "Missing trackside view")
	await capture("bookmark")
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
	check(drive.trial.valid and drive.trial.saved, "Missing street circuit best")
	check(drive.trial.sections.size() == 7, "Missing corner review")
	await capture("trial-finish")
	var best: int = drive.trial.best.duration
	var old: String = drive.trial.key
	drive.action("restart")
	drive.action("circuit/9590")
	await process_frame
	check(app.drive.track.id == V.MONZA and app.drive.trial, "Lost trial on switch")
	check(not app.drive.views.bookmark(0), "Camera leaked")
	check(app.drive.controls.braking_help == 1, "Lost brake settings")
	check(not app.drive.trial.best.duration and app.drive.trial.key != old, "Crossed PBs at Monza")
	check(app.drive.trial.key.begins_with("monza-9590-v2-"), "Changed legacy Monza keys")
	app.drive.action("circuit/%d" % track.id)
	await process_frame
	drive = app.drive
	check(drive.trial.best.duration == best and best > 70000, "Lost saved street circuit ghost")
	check(drive.views.bookmark(0).marker.z == marker, "Lost camera preset")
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
