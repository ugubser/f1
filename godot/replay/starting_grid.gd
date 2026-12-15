extends RefCounted
## The historical API can identify a standing start. Replace the grid
## strokes for that session. The road, timing stripe and car samples stay put.
const Road = preload("res://replay/road.gd")
const Vehicle = preload("res://replay/vehicle.gd")
const MIN_BOXES := 10
const BARS := [
	# Forward and right extents relative to the API's grid point.
	[3., 3.135, -1.37, 1.37],
	[1., 3., -1.37, -1.255],
	[1., 3., 1.255, 1.37],
	[1.94, 2.06, -.17, .17],
]
var originals := {}
var paint: MeshInstance3D
var count := 0


func clear():
	if is_instance_valid(paint):
		paint.free()
	paint = null
	count = 0
	for item in originals:
		if is_instance_valid(item):
			item.mesh = originals[item][0]
			item.visible = originals[item][1]
	originals.clear()


# Back-to-back sessions can share a PackedScene. Don't edit a shared mesh.
# A stale mask must leave *all* the original batches intact.
func replacements(city: Node3D, mask: Dictionary) -> Dictionary:
	var updates := {}
	var found := {}
	for item in city.get_children():
		if not item is MeshInstance3D or not item.mesh:
			continue
		var mesh: Mesh = item.mesh
		if mesh.get_surface_count() != 1 or not float(mesh.surface_get_array_len(0)) in mask.sizes:
			continue
		if mesh.surface_get_array_index_len(0) <= 0:
			continue
		var arrays := mesh.surface_get_arrays(0)
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var hash := HashingContext.new()
		hash.start(HashingContext.HASH_SHA256)
		hash.update(arrays[Mesh.ARRAY_VERTEX].to_byte_array())
		hash.update(indices.to_byte_array())
		var key := hash.finish().hex_encode()
		if not mask.surfaces.has(key):
			continue
		if found.has(key):
			return {}
		found[key] = true
		var spans: Array = mask.surfaces[key]
		if spans.is_empty() or spans.size() % 2:
			return {}
		var kept := PackedInt32Array()
		var cursor := 0
		for j in range(0, spans.size(), 2):
			var a := int(spans[j])
			var b := int(spans[j + 1])
			if a < cursor or b <= a or b > indices.size() or a % 3 or b % 3:
				return {}
			kept.append_array(indices.slice(cursor, a))
			cursor = b
		kept.append_array(indices.slice(cursor))
		var replacement: ArrayMesh
		if not kept.is_empty():
			replacement = ArrayMesh.new()
			arrays[Mesh.ARRAY_INDEX] = kept
			replacement.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			replacement.surface_set_material(0, mesh.surface_get_material(0))
		updates[item] = replacement
	return updates if updates.size() == mask.surfaces.size() else {}


func slots(road: Road, center: Vector2, boxes: Array) -> Array[Transform3D]:
	var poses: Array[Transform3D] = []
	var projection := Road.RoadSample.new()
	var span := Rect2()
	var lanes := {}
	for box in boxes:
		var xy := Vector2(box.x, box.y)
		var p := road.world(xy)
		var point := Vector2(p.x, p.z)
		# Even a 22-car grid extends only 84 m either side of its midpoint.
		# Allow for season registration, never paint a pit start or a stray fix.
		if point.distance_to(center) > 100. or absf(box.offset) < 2.:
			continue
		var pose := road.pose(xy, box.offset, projection)
		if pose == Transform3D.IDENTITY or projection.station >= road.main_size:
			continue
		var right := road.tangent(projection.station).cross(Vector3.UP).normalized()
		if absf((p - road.line[projection.station]).dot(right)) > 1.4:
			continue
		var overlap := false
		for other in poses:
			var delta := pose.origin - other.origin
			if absf(delta.dot(right)) < 2.8 and delta.length() < 5.6:
				overlap = true
				break
		if overlap:
			continue
		span = Rect2(point, Vector2.ZERO) if poses.is_empty() else span.expand(point)
		poses.append(pose)
		lanes[signf(box.offset)] = true
	# Reject bunched opening samples, e.g. the rolling pack at Miami 2025.
	if poses.size() < MIN_BOXES or lanes.size() < 2 or span.size.length() < 70.:
		poses.clear()
	return poses


# Project each corner of every stroke onto the same baked triangles the
# tyres use. Reject an unsupported slot instead of painting in mid-air.
func strokes(vehicle: Vehicle, pose: Transform3D) -> PackedVector3Array:
	var vertices := PackedVector3Array()
	for bar in BARS:
		for j in [0, 1, 3, 2]:
			var p := pose * Vector3(bar[j & 1], .35, bar[2 + (j >> 1)])
			var gap := vehicle.surface_distance(p, Vector3.DOWN, .382)
			if absf(gap - .382) > .15:
				return PackedVector3Array()
			p.y += .024 - gap
			vertices.append(p)
	return vertices


# The conventional starting stripe is a separate Blender primitive from
# the chequered finish. Move it forward only if a nose would reach it.
func stripe(
	road: Road, vehicle: Vehicle, start: Array, poses: Array[Transform3D]
) -> PackedVector3Array:
	var center := Vector3(start[0], 0., start[1])
	var station := road.nearest(center, Vector2.ZERO)
	if station < 0 or station >= road.main_size or start[2] <= .1:
		return PackedVector3Array()
	var forward := road.tangent(station)
	var right := forward.cross(Vector3.UP).normalized()
	center.y = road.line[station].y
	var advance := 0.
	for pose in poses:
		advance = maxf(advance, (pose.origin - center).dot(forward) + 5.0675)
	center += forward * advance
	# Drape both long edges in short sections to follow any crossfall.
	var half: float = start[2] * .5 - .05
	var steps := ceili(half * 4.)
	var vertices := PackedVector3Array()
	for i in range(-steps, steps + 1):
		var middle := center + right * (half * i / steps)
		var pair := PackedVector3Array()
		for side in [-.125, .125]:
			var p: Vector3 = middle + forward * side + Vector3.UP * .55
			var gap := vehicle.surface_distance(p, Vector3.DOWN, .55)
			if absf(gap - .55) > .4:
				break
			p.y += .024 - gap
			pair.append(p)
		if pair.size() == 2:
			vertices.append_array(pair)
		elif absi(i) < steps - 3:
			return PackedVector3Array()
	return vertices


func apply(
	city: Node3D, mask: Dictionary, road: Road, vehicle: Vehicle, boxes: Array, night: bool
) -> int:
	clear()
	if boxes.size() < MIN_BOXES:
		return 0
	var center := Vector2(mask.center[0], mask.center[1])
	var batch := SurfaceTool.new()
	batch.begin(Mesh.PRIMITIVE_TRIANGLES)
	var placed: Array[Transform3D] = []
	for pose in slots(road, center, boxes):
		var vertices := strokes(vehicle, pose)
		if vertices.is_empty():
			continue
		batch.set_normal(pose.basis.y)
		for i in BARS.size():
			var color := Color("f9c333") if i == 3 else Color("eeeee6")
			color.a = 0. if night else .55
			batch.set_color(color)
			for j in [0, 1, 2, 0, 2, 3]:
				batch.add_vertex(vertices[4 * i + j])
		placed.append(pose)
	if placed.size() < MIN_BOXES:
		return 0
	if mask.has("start"):
		var bar := stripe(road, vehicle, mask.start, placed)
		if bar.is_empty():
			return 0
		batch.set_normal(Vector3.UP)
		batch.set_color(Color(Color("eeeee6"), 0. if night else .55))
		for i in range(0, bar.size() - 2, 2):
			for j in [0, 1, 3, 0, 3, 2]:
				batch.add_vertex(bar[i + j])
	var updates := replacements(city, mask)
	if updates.is_empty():
		push_warning("Starting paint differs from the survey. Keeping the offline grid.")
		return 0
	paint = MeshInstance3D.new()
	paint.name = "SessionGrid"
	paint.mesh = batch.commit()
	paint.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for item in updates:
		originals[item] = [item.mesh, item.visible]
		if not paint.material_override or item.name.begins_with("Surfaces"):
			paint.material_override = item.get_active_material(0)
		if updates[item]:
			item.mesh = updates[item]
		else:
			item.visible = false
	city.add_child(paint)
	count = placed.size()
	return count
