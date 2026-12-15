extends SceneTree
## Run via node godot/tests/seasons.mjs. Exercise the actual venue switch,
## session fit, livery, pit and starting-grid code, with no live connection.
const Venues = preload("res://venues.gd")
const Road = preload("res://replay/road.gd")
var viewer
var race
var failures := 0
var session := 0
var source_races := 0
var max_error := 0.


func _initialize():
	run.call_deferred()


func check(ok: bool, reason: String):
	if not ok:
		if failures < 20:
			push_error("Session %d · %s" % [session, reason])
		failures += 1


func run():
	var args := OS.get_cmdline_user_args()
	var root_dir := args[0]
	var results := []
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	viewer.hud.visible = false
	race = viewer.race
	var groups := {}
	for file in DirAccess.get_files_at(root_dir):
		if not file.ends_with(".json") or not file.get_basename().is_valid_int():
			continue
		var data: Dictionary = JSON.parse_string(
			FileAccess.get_file_as_string(root_dir.path_join(file))
		)
		var id: int = viewer.calendar.reference_id(data.circuit, int(data.id))
		groups.get_or_add(id, []).append(data)
	for id in groups:
		for data in groups[id]:
			session = int(data.id)
			var rows := (
				FileAccess
				. get_file_as_bytes(root_dir.path_join("%d.points" % session))
				. to_int32_array()
			)
			check(not rows.is_empty() and rows.size() % 5 == 0, "Invalid sample stream")
			if not prepare(id, data):
				continue
			var report := audit(data, rows)
			results.append(report)
			print("Reviewed ", JSON.stringify(report))
			race.clear_field()
			check(
				not race.starting_grid.paint and race.starting_grid.originals.is_empty(),
				"Grid remained after stop"
			)
	check(not results.is_empty(), "No sessions")
	var output := FileAccess.open(args[1], FileAccess.WRITE)
	output.store_string(JSON.stringify(results))
	output.close()
	print(
		(
			"%d original surveys, %d session fits, largest RMS error %.2f m"
			% [source_races, results.size() - source_races, max_error]
		)
	)
	print("Reviewed ", results.size(), " historical races, failures = ", failures)
	quit(int(failures > 0))


# A later race at the same venue can leave its transform on the loaded road.
# Check the actual session lap, which may differ from registration.mjs's fast lap.
func check_alignment(id: int, points: Array):
	var road: Road = race.road
	if session == id:
		source_races += 1
		check(
			road.fit == road.original_fit and road.offset == road.original_offset,
			"Lost the original survey transform"
		)
		return
	var alignment: Dictionary = viewer.calendar.register(viewer.path, points)
	if not alignment:
		check(false, "Missing session fit")
		return
	check(
		road.fit == alignment.fit and road.offset == alignment.offset,
		"Retained another session's transform"
	)
	max_error = maxf(max_error, alignment.error)
	check(alignment.error <= 3., "Session fit exceeds 3 m RMS")


func prepare(id: int, data: Dictionary) -> bool:
	race.api.loaded = true
	race.api.race_id = session
	race.motion.cars.clear()
	for entry in data.roster:
		race.motion.cars[int(entry[0])] = {"teamName": entry[1], "color": "#808080"}
	race.motion.state = {
		"id": "inspection",
		"geometryRevision": 1,
		"session": {"key": session, "start": str(int(data.year)), "circuit": data.circuit},
		"geometry": data.geometry,
	}
	viewer.prepare_session()
	if not race.native or not Venues.RACES.has(id) or race.circuit != id:
		check(false, "Failed to load the surveyed edition")
		return false
	check_alignment(id, data.geometry.points)
	check(viewer.architecture == Venues.era(id, int(data.year)), "Unexpected architecture")
	check(race.models.size() == data.roster.size(), "Incomplete roster")
	for entry in data.roster:
		var car: MeshInstance3D = race.models[int(entry[0])]
		var paint: ShaderMaterial = car.material_override
		var decals: Texture2D = paint.get_shader_parameter("decals")
		check(car.mesh != null and decals != null, "Missing car or livery for %d" % entry[0])
		if car.mesh and decals:
			var spec: Dictionary = race.catalog["%d/%s" % [data.year, entry[1]]]
			var chassis: String = "SF24Chassis" if spec.chassis == "16-55" else spec.chassis
			check(
				car.mesh.resource_path.get_file() == chassis + ".res",
				"Wrong chassis for %d" % entry[0]
			)
			check(race.vehicle.axles[car].size() == 4, "Incomplete wheel set for %d" % entry[0])
			var prefix: String = "" if data.year == 2024 else spec.chassis + "-"
			check(
				decals.resource_path.get_file() == "%s%d.png" % [prefix, entry[0]],
				"Wrong number or season"
			)
	return true


func wheels(car: MeshInstance3D, pose: Transform3D, result: Dictionary):
	car.transform = pose
	race.vehicle.present(car, race.road, Color.WHITE, false)
	for axle in race.vehicle.axles[car]:
		var gap: float = race.vehicle.surface_distance(
			pose * axle.pivot.position, -pose.basis.y, race.vehicle.RADIUS
		)
		check(absf(gap - race.vehicle.RADIUS) <= .035, "Unsupported tyre at %s" % pose.origin)
		result.contacts += 1


func check_grid(data: Dictionary, result: Dictionary):
	var grid = race.starting_grid
	var boxes: Array = data.geometry.get("gridBoxes", [])
	result.anchors = boxes.size()
	if not grid.paint:
		check(boxes.is_empty() or session == 10033, "Missing session grid")
		return
	check(grid.paint.material_override != null, "Grid lost its road material")
	var mask: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string("res://art/%s/grid.json" % result.venue)
	)
	var center := Vector2(mask.center[0], mask.center[1])
	var car: MeshInstance3D = race.models.values()[0]
	var vertices: PackedVector3Array = grid.paint.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	for pose in grid.slots(race.road, center, boxes):
		var offset: int = 24 * result.marks
		var nose: Vector3 = (vertices[offset] + vertices[offset + 2]) * .5
		check(nose.distance_to(pose * Vector3(3.0675, 0, 0)) < .04, "Misplaced nose bar")
		var source: Dictionary = race.road.session_point(pose.origin)
		race.road.pose(Vector2(source.x, source.y), 0., race.projections[car])
		wheels(car, pose, result)
		result.marks += 1
	check(result.marks == grid.count, "Wrong stroke count")
	if mask.has("start"):
		var stripe := vertices.slice(24 * result.marks)
		check(not stripe.is_empty(), "Missing start stripe")
		for p in grid.slots(race.road, center, boxes):
			var nearest := INF
			for v in stripe:
				nearest = minf(nearest, (v - p.origin).dot(p.basis.x))
			check(nearest > 3.4, "Starting stripe crosses a grid box")


func check_stop(driver: int, xy: Vector2, lateral: float, result: Dictionary):
	result.stops += 1
	var car: MeshInstance3D = race.models[driver]
	var road: Road = race.road
	var projection: Road.RoadSample = race.projections[car]
	var service := road.pose(xy, lateral, projection)
	var i := projection.station
	var j := i - road.main_size
	if service == Transform3D.IDENTITY:
		result.offsite += 1
		return
	if j < 0:
		result.outside += 1
		return
	var measured := road.pose(xy, 0.)
	var right := road.tangent(i).cross(Vector3.UP).normalized() * road.garage_side
	var before := (measured.origin - road.line[i]).dot(right)
	var after := (service.origin - road.line[i]).dot(right)
	if j < road.service_bounds.x or j > road.service_bounds.y:
		result.outside += 1
		check(service.is_equal_approx(measured), "Moved a car beyond the apron")
		return
	check(
		after >= before - .005 and after <= maxf(before, road.box_distance) + .01,
		"Crossed the service mark"
	)
	result.apron += 1
	wheels(car, service, result)
	if j > road.service_bounds.x + 8 and j < road.service_bounds.y - 8:
		result.interior += 1
		check(
			absf(after - road.box_distance) < .02,
			"Missed the service line at %d (%.2f to %.2f)" % [j, before, after]
		)


func audit(data: Dictionary, rows: PackedInt32Array) -> Dictionary:
	var road: Road = race.road
	var result := {
		"id": session,
		"year": int(data.year),
		"venue": Venues.RACES[race.circuit].slug,
		"survey": race.circuit,
		"architecture": viewer.architecture,
		"cars": data.roster.size(),
		"drivers": 0,
		"points": rows.size() / 5,
		"anchors": 0,
		"marks": 0,
		"pit": data.pitStatus,
		"stops": 0,
		"offsite": 0,
		"outside": 0,
		"apron": 0,
		"interior": 0,
		"jumps": 0,
		"walls": 0,
		"contacts": 0,
	}
	check_grid(data, result)
	var stops := {}
	for n in data.lines:
		for segment in data.lines[n]:
			# Suzuka and Monaco 2024 resume after red flags. A visit from
			# the earlier start may precede the API's first replay frame.
			if segment.full < data.start or segment.full > data.end:
				continue
			if is_equal_approx(absf(segment.offset), road.SERVICE_HINT):
				stops.get_or_add(int(n), {})[int(segment.full - data.start)] = segment.offset
	var sample := {"recorded_xy": Vector2.ZERO, "course": Vector2.ZERO, "segment_ms": 0}
	var previous := -1
	for k in range(0, rows.size(), 5):
		var t := rows[k]
		var driver := rows[k + 1]
		if driver != previous:
			result.drivers += 1
			previous = driver
		var xy := Vector2(rows[k + 2], rows[k + 3])
		if stops.has(driver) and stops[driver].has(t):
			check_stop(driver, xy, stops[driver][t], result)
			stops[driver].erase(t)
		if k + 5 >= rows.size() or rows[k + 6] != driver:
			continue
		var dt := rows[k + 5] - t
		if dt <= 0 or dt > 5000:
			continue
		var course := Vector2(rows[k + 7], rows[k + 8]) - xy
		sample.recorded_xy = xy
		sample.segment_ms = dt
		sample.course = course
		if not road.discontinuity(sample):
			continue
		if course.length() > maxf(250., 1.667 * dt):
			result.jumps += 1
		else:
			result.walls += 1
		sample.recorded_lateral = rows[k + 4] * .001
		sample.xy = xy + course * .5
		sample.lateral = (rows[k + 4] + rows[k + 9]) * .0005
		var projection := Road.RoadSample.new()
		var held := road.sample_pose(sample, projection)
		check(
			projection.held and held == road.pose(xy, sample.recorded_lateral),
			"Interpolated across a break"
		)
	for visits in stops.values():
		check(visits.is_empty(), "Unverified pit sample")
	return result
