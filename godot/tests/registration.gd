extends SceneTree


## Run via node godot/tests/registration.mjs.
func _initialize():
	var cal = preload("res://calendar.gd").new()
	var venues = preload("res://venues.gd")
	var paths = {}
	var count := 0
	var largest := 0.
	for row in JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])):
		if not cal.sites.has(row[0]):
			push_error("Missing circuit " + row[0])
			quit(1)
			return
		var id = cal.reference_id(row[0], int(row[1]))
		if not paths.has(id):
			var data = (
				JSON.parse_string(
					FileAccess.get_file_as_string(
						venues.directory(id) + venues.RACES[id].slug + ".json"
					)
				)
				if venues.RACES.has(id)
				else cal.survey(id)
			)
			paths[id] = PackedVector3Array()
			for v in data.path:
				paths[id].append(Vector3(v[0], v[1], v[2]))
		var fit = cal.register(paths[id], row[2])
		if not fit or fit.error > 3:
			push_error("Unmatched session %s at %s" % [row[1], row[0]])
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
