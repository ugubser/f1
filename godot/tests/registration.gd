extends SceneTree


## Run via node godot/tests/registration.mjs.
func _initialize():
	var cal = preload("res://calendar.gd").new()
	var venues = preload("res://venues.gd")
	var paths = {}
	var pits = {}
	var count := 0
	var largest := 0.
	for row in JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])):
		if not cal.sites.has(row[0]):
			push_error("Missing circuit " + row[0])
			quit(1)
			return
		var id = cal.reference_id(row[0], int(row[1]))
		if not paths.has(id):
			var data = venues.survey(id) if venues.RACES.has(id) else cal.survey(id)
			paths[id] = PackedVector3Array()
			pits[id] = data.get("pit", [])
			for v in data.path:
				paths[id].append(Vector3(v[0], v[1], v[2]))
		var fit = cal.register(paths[id], row[2])
		if not fit or fit.error > 3:
			push_error("Unmatched session %s at %s" % [row[1], row[0]])
			quit(1)
			return
		var venue: Dictionary = venues.RACES.get(id, {})
		if (
			venue.has("crossing")
			and not crosses_twice(paths[id], pits[id], row, fit, venue.crossing)
		):
			push_error("Missing crossing coverage at %s" % row[1])
			quit(1)
			return
		largest = maxf(largest, fit.error)
		count += 1
	print(
		(
			"Registered %d races on %d surveys, largest RMS error %.2f m"
			% [count, paths.size(), largest]
		)
	)
	quit(0 if paths.size() == cal.names.size() else 1)


## Check both decks in recorded laps and pit exits. The approach 40 m before the
## crossing is unambiguous. Use that deck as ground truth through the junction.
func crosses_twice(
	path: PackedVector3Array, pit: Array, row: Array, fit: Dictionary, decks: Vector2i
) -> bool:
	var road = preload("res://replay/road.gd").new(path, pit)
	road.fit = fit.fit
	road.offset = fit.offset
	road.crossing = decks
	var projection = road.RoadSample.new()
	var center: Vector3 = road.line[decks.x]
	var expected := -1
	var seen := {}
	# The hairpin at the bottom of Yas Marina's ramp folds 64 m of
	# pit road into the 44 m test radius.
	var span := 80 if decks.x >= path.size() else 60
	var points: Array = row[2]
	if row[3]:
		points = points + row[3]
	for i in range(points.size() - 1):
		var a: Array = points[i]
		var b: Array = points[i + 1]
		var start := Vector2(a[1], a[2])
		var course := Vector2(b[1], b[2]) - start
		if b[0] <= a[0] or b[0] - a[0] > 1000:
			expected = -1
			continue
		var delta: Vector3 = road.world(start) - center
		if Vector2(delta.x, delta.z).length() > 145.:
			continue
		var steps := maxi(1, ceili(course.length() / 10.))
		for k in steps:
			var xy := start + course * (float(k) / steps)
			delta = road.world(xy) - center
			var distance := Vector2(delta.x, delta.z).length()
			if distance > 44.:
				expected = -1
				continue
			var pose: Transform3D = road.pose(xy, 0., projection, course)
			if distance > 32. and expected == -1:
				expected = decks.x if abs(projection.station - decks.x) < span else decks.y
			if expected == -1 or abs(projection.station - expected) > span:
				push_error("Changed decks during session %s near %d" % [row[1], expected])
				return false
			if distance < 6.:
				seen[expected] = true
				if absf(pose.origin.y - road.line[expected].y) > .6:
					return false
	return seen.has(decks.x) and seen.has(decks.y)
