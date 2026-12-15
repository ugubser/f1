extends SceneTree
## Deterministic fixtures on the actual packed roads. No API or network required.
const Venues = preload("res://venues.gd")
var failures := 0


func _initialize():
	run.call_deferred()


func check(ok: bool, reason: String):
	if not ok:
		push_error(reason)
		failures += 1


func opening(road, center: Vector2, count: int) -> Array:
	var index: int = road.nearest(Vector3(center.x, 0, center.y), Vector2.ZERO)
	var boxes := []
	for i in count:
		var p: Vector3 = road.line[road.shift(index, 4 * (count - 1) - i * 8)]
		var box: Dictionary = road.session_point(p)
		box.offset = 2.75 if i % 2 else -2.75
		boxes.append(box)
	return boxes


func run():
	var viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	var race = viewer.race
	var grid = race.starting_grid
	for id in Venues.RACES:
		viewer.load_city(id)
		var city = viewer.city
		var slug: String = Venues.RACES[id].slug
		var file := "res://art/%s/grid.json" % slug
		var mask: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file))
		check(
			(
				not mask.surfaces.is_empty()
				and grid.replacements(city, mask).size() == mask.surfaces.size()
			),
			"Starting paint does not match the baked meshes in " + slug
		)
		# Exercise each type of master with synthetic starts, even when the
		# historical replay has no reliable standing grid.
		if id not in [9523, 11369, 9644, 9582]:
			continue
		var center := Vector2(mask.center[0], mask.center[1])
		var count := 22 if id == 11369 else 20
		var boxes := opening(race.road, center, count)
		var saved := boxes.duplicate(true)
		var extra := boxes.duplicate(true)
		extra.append(boxes.front())
		extra.append({"x": 500000, "y": 500000, "offset": -2.75})
		check(
			grid.slots(race.road, center, extra).size() == count,
			"Duplicate or remote box in " + slug
		)
		var bunched := boxes.duplicate(true)
		for i in count:
			bunched[i] = boxes[i % 6]
		check(grid.slots(race.road, center, bunched).is_empty(), "Invalid start accepted")
		var stale := mask.duplicate(true)
		stale.surfaces["stale"] = [0, 3]
		check(grid.replacements(city, stale).is_empty(), "Accepted a partial signature")
		stale = mask.duplicate(true)
		stale.surfaces[stale.surfaces.keys()[0]] = [0, 7]
		check(grid.replacements(city, stale).is_empty(), "Split a triangle")
		race.motion.state = {"geometry": {"gridBoxes": boxes}}
		race.activate_scene(2024)
		check(
			grid.paint != null and grid.originals.size() == mask.surfaces.size(),
			"Missing grid in " + slug
		)
		if not grid.paint:
			continue
		var originals: Dictionary = grid.originals.duplicate()
		var shared := false
		for obj in originals:
			if obj.visible:
				shared = true
				var original: Mesh = originals[obj][0]
				check(obj.mesh != original, "Modified a shared mesh")
				check(
					(
						original.surface_get_array_index_len(0)
						> obj.mesh.surface_get_array_index_len(0)
					),
					"Box left on mixed surface"
				)
		if id == 9523:
			check(shared, "Removed Monaco asphalt")
		var vertices: PackedVector3Array = grid.paint.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		check(grid.count == count, "Box count in " + slug)
		if mask.has("start"):
			check(vertices.size() > count * 24, "Lost start stripe")
			var poses = grid.slots(race.road, center, boxes)
			check(
				grid.stripe(race.road, race.vehicle, [500000, 500000, 14], poses).is_empty(),
				"Accepted a stripe outside the survey"
			)
			var front: Transform3D = poses[0]
			var line: Vector3 = vertices[count * 24]
			check(
				(line - front.origin).dot(front.basis.x) > 4.4,
				"Start stripe touches the front wing"
			)
		else:
			check(vertices.size() == count * 24, "Stroke count in " + slug)
		for v in vertices:
			var gap: float = race.vehicle.surface_distance(v + Vector3.UP * .25, Vector3.DOWN, .274)
			check(absf(gap - .274) < .001, "Floating paint in " + slug)
		check(saved == boxes, "API grid mutated")
		race.clear_field()
		check(not grid.paint and not city.has_node("SessionGrid"), "Retained session paint")
		for obj in originals:
			check(
				obj.mesh == originals[obj][0] and obj.visible == originals[obj][1],
				"Offline artwork not restored"
			)
		race.api.live = true
		race.activate_scene(2024)
		check(not grid.paint, "Replayed grid in a live view")
		race.api.live = false
		race.motion.state.geometry.gridBoxes = boxes.slice(0, 9)
		race.activate_scene(2024)
		check(not grid.paint, "Accepted a partial grid")
		race.motion.state.geometry.gridBoxes = boxes
		race.activate_scene(2024)
		# Leave the paint in place through load_city and destruction of the old scene.
	viewer.load_city(11245)
	check(not grid.paint and grid.originals.is_empty(), "Previous grid leaked into another venue")
	print("Starting grid checks finished, failures = ", failures)
	quit(int(failures > 0))
