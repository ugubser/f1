extends SceneTree
var failures := 0


func check(value: bool, reason: String):
	if not value:
		push_error(reason)
		failures += 1


func check_pit_entry(id: int, a: Vector2, b: Vector2, dt: int, blocked: bool):
	var data := preload("res://venues.gd").survey(id)
	var path := PackedVector3Array()
	for p in data.path:
		path.append(Vector3(p[0], p[1], p[2]))
	var road := preload("res://replay/road.gd").new(path, data.pit, data)
	var m := preload("res://replay/motion.gd").new()
	m.state = {"source": "history", "rendering": {"maxGapMs": 5000, "staleAfterMs": 2000}}
	m.points[1] = [[0, a.x, a.y, 0, 0.], [dt, b.x, b.y, 0, 0.]]
	var projection = road.RoadSample.new()
	for t in [0., .25, .5, .75, 1., .5]:
		var sample := m.sample(1, t * dt)
		var pose := road.sample_pose(sample, projection)
		var xy := a.lerp(b, t)
		check(sample.xy == xy, "Changed map position in %s" % id)
		var held: bool = blocked and t < 1.
		check(projection.held == held, "Wrong pit entry decision at %s in %s" % [t, id])
		var expected := road.pose(a if held else xy, 0.)
		check(pose.is_equal_approx(expected), "Unexpected 3D position in %s" % id)
		check((pose == Transform3D.IDENTITY) == (id == 11245 and held), "Placeholder in %s" % id)


func _initialize():
	# Real consecutive fixes at Jeddah's wall, Zandvoort's divider nose,
	# Imola's open fork and Shanghai's off-circuit placeholder.
	check_pit_entry(9480, Vector2(-1156, -174), Vector2(-1271, -211), 220, true)
	check_pit_entry(9582, Vector2(-104, 2201), Vector2(47, 2288), 280, true)
	check_pit_entry(9515, Vector2(581, -1093), Vector2(487, -1037), 140, false)
	check_pit_entry(11245, Vector2(-8325, -7058), Vector2(-2927, -2203), 819, true)
	var api = preload("res://replay/client.gd").new()
	check(
		api.valid_origin("http://localhost:3000") and api.valid_origin("https://f1.tribecans.com"),
		"Origin rejected"
	)
	for invalid in [
		"http://example.org",
		"http://127.0.0.1.example.org",
		"https://user@host",
		"https://host/?a=b"
	]:
		check(not api.valid_origin(invalid), "Unsafe origin accepted")
	var m = api.motion
	var view = {
		"motionEpoch": "a",
		"source": "history",
		"session": {"key": 9523},
		"sequence": 1,
		"serverTime": 1000000,
		"cars": [{"driverNumber": 4, "abbreviation": "NOR", "position": 2}],
		"playback": {"time": 1000, "start": 1000, "end": 40000, "speed": 1, "playing": true},
		"rendering": {"maxGapMs": 5000, "staleAfterMs": 2000}
	}
	check(m.snapshot(view, 100), "Snapshot")
	m.pong(90, 110, 1000000)
	m.pong(90, 180, 1001000)
	check(m.time_ms(110) == -1 and m.buffering, "Wait for coverage")
	var car = {
		"driverNumber": 4,
		"points": [[1000, 20, 4, 0], [2000, 40, 8, 0]],
		"lateralMm": [0, 1000],
		"telemetry": [[1000, 100, 4], [2000, 150, 6]]
	}
	check(
		m.coordinates({"epoch": "a", "replace": true, "until": 2000, "cars": [car]}, 100), "Window"
	)
	check(m.time_ms(600) == 1500 and not m.buffering, "Midpoint clock")
	check(
		m.sample(4, 1500).xy == Vector2(30, 6) and m.sample(4, 1500).lateral == 0.5, "Interpolate"
	)
	check(m.instruments(4, 1999)[1] == 100 and m.instruments(4, 999).is_empty(), "Future telemetry")
	check(m.time_ms(1800) == 2000 and m.buffering, "Underrun")
	var refill = {
		"epoch": "a",
		"replace": false,
		"until": 12000,
		"cars": [{"driverNumber": 4, "points": [[2000, 45, 8, 0], [11000, 300, 8, 0]]}]
	}
	check(m.coordinates(refill, 1800), "Refill")
	check(m.points[4].size() == 3 and m.sample(4, 2000).lateral == 0.0, "Boundary correction")
	check(m.sample(4, 1500).course == Vector2(25, 4), "Course from recorded segment")
	check(m.sample(4, 4500).course == Vector2(25, 4), "Course at buffer end")
	check(m.sample(4, 11000).course == Vector2.ZERO, "No course across a long gap")
	check(m.sample(4, 4500).stale and m.sample(4, 4500).xy.x == 45, "Hold stale position")
	check(m.sample(4, 8000).is_empty() and m.instruments(4, 8000).is_empty(), "Hide across gaps")
	check(m.sample(4, 900).is_empty(), "No future position")
	m.delta(
		{
			"epoch": "a",
			"viewSequence": 3,
			"serverTime": 1000600,
			"revision": 2,
			"changes": {"lap": 2},
			"cars": {"remove": [], "upsert": [{"driverNumber": 4, "position": 1}]}
		}
	)
	check(
		m.cars[4].position == 1 and m.cars[4].abbreviation == "NOR" and m.time_ms(2100) == 3000,
		"Delta must preserve anchor"
	)
	m.snapshot({"source": "history", "session": null, "sequence": 2, "motionEpoch": "old"}, 2000)
	check(m.state.motionEpoch == "a", "Obsolete snapshot")
	var jump = view.duplicate(true)
	jump.sequence = 4
	jump.motionEpoch = "b"
	m.snapshot(jump, 2000)
	m.coordinates(refill, 2000)
	check(m.points.is_empty() and m.telemetry.is_empty(), "Old epoch repopulated window")
	var live := {
		"source": "live",
		"session": {"key": 300},
		"motionEpoch": "stream",
		"sequence": 5,
		"status": "streaming",
		"serverTime": 1000000,
		"cars": [{"driverNumber": 4, "location": {"x": 24, "y": 5}}],
		"playback": {"time": 970000, "delayMs": 30000},
		"rendering": {"maxGapMs": 5000, "staleAfterMs": 2000, "liveBufferMs": 300}
	}
	m.snapshot(live, 100)
	check(
		m.coordinates(
			{
				"epoch": "stream",
				"replace": true,
				"until": null,
				"latest": 970000,
				"cars": [{"driverNumber": 4, "points": [[969500, 20, 5, 0], [970000, 25, 5, 0]]}]
			},
			100
		),
		"Live packet"
	)
	check(m.time_ms(100) == 969700 and m.sample(4, 969700, 100).xy.x == 22, "Live buffer")
	check(m.time_ms(900) == 970000 and m.sample(4, 970000, 2700).stale, "Capped live clock")
	check(m.sample(4, 970000, 5200).is_empty(), "Delayed live position too old")
	m.cars[4].location = null
	check(m.sample(4, 970000, 200).is_empty(), "Authoritative hidden position")
	live = live.duplicate(true)
	live.sequence = 6
	live.motionEpoch = "disconnected"
	live.status = "disconnected"
	live.cars = []
	m.snapshot(live, 300)
	check(
		m.time_ms(300) == -1 and m.points.is_empty() and m.cars.is_empty(),
		"Stale live data on disconnect"
	)
	api.free()
	print("Native motion checks finished, failures = ", failures)
	quit(1 if failures else 0)
