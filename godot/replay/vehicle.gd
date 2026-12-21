extends RefCounted
## Shared rendering and tyre contact. Replays derive wheel motion from the
## surveyed position. Drive supplies the simulated travel and steering.
const PAINT = preload("res://art/cars/paint.gdshader")
const Cockpit = preload("res://visuals/cockpit.gd")
const Venues = preload("res://venues.gd")
const RADIUS := 0.348
const TILE := 5.0
static var helmets: Dictionary = JSON.parse_string(
	FileAccess.get_file_as_string("res://art/cars/helmets.json")
)
static var catalog: Dictionary = JSON.parse_string(
	FileAccess.get_file_as_string("res://art/cars/catalog.json")
)
var contact := PlaneMesh.new()
var surface := {}
var axles := {}
var projections := {}
var stations := PackedFloat64Array()
var headings := PackedFloat64Array()
var lap_size := 0
var circuit := Venues.MONZA
var shared := {}


class Body:
	extends MeshInstance3D
	var kit: Cockpit


func _init(road, directory: String, faces := [], venue := Venues.MONZA):
	circuit = venue
	contact.size = Vector2(6.4, 2.8)
	var shade := ShaderMaterial.new()
	shade.shader = preload("res://art/cars/contact.gdshader")
	contact.material = shade
	lap_size = road.main_size
	var distance := 0.0
	var angle := 0.0
	for i in road.line.size():
		if i == lap_size:
			distance = 0.0
			angle = 0.0
		elif i > 0:
			distance += road.line[i].distance_to(road.line[i - 1])
			angle += road.tangent(i - 1).signed_angle_to(road.tangent(i), Vector3.UP)
		stations.append(distance)
		headings.append(angle)
	if directory:
		faces = JSON.parse_string(FileAccess.get_file_as_string(directory + "road.json"))
	for points in faces:
		var triangle := PackedVector3Array()
		var bounds := AABB()
		for p in points:
			var v := Vector3(p[0], p[1], p[2])
			bounds = AABB(v, Vector3.ZERO) if triangle.is_empty() else bounds.expand(v)
			triangle.append(v)
		# An edge can round out of both adjacent triangles at kilometre-scale
		# coordinates. Overlap their borders by a few millimetres in-plane.
		var centroid := (triangle[0] + triangle[1] + triangle[2]) / 3.0
		for i in 3:
			triangle[i] += (triangle[i] - centroid) * 0.0006
		bounds = bounds.grow(0.5)
		for x in range(floori(bounds.position.x / TILE), floori(bounds.end.x / TILE) + 1):
			for z in range(floori(bounds.position.z / TILE), floori(bounds.end.z / TILE) + 1):
				surface.get_or_add(Vector2i(x, z), []).append(triangle)


func make_car(
	number: int, pair: String, art: String, tint := Color.WHITE, night := false, bay := false
) -> MeshInstance3D:
	var car := Body.new()
	if pair != "16-55":
		car.mesh = load("res://art/cars/" + pair + ".res")
	var paint := ShaderMaterial.new()
	paint.shader = PAINT
	paint.set_shader_parameter(
		"helmet", Color(helmets.get(pair + "/" + str(number), helmets.get(str(number), "f4dc58")))
	)
	paint.set_shader_parameter("night", night)
	paint.set_shader_parameter("bay", bay)
	paint.set_shader_parameter("decals", load("res://art/cars/" + art + ".png") if art else null)
	if not art:
		paint.set_shader_parameter("neutral", true)
		paint.set_shader_parameter("team_color", tint)
	car.material_override = paint
	var shadow := MeshInstance3D.new()
	shadow.mesh = contact
	shadow.position.y = -.007
	shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	shadow.visibility_range_end = 65
	car.add_child(shadow)
	attach(car)
	if art and circuit != 0:
		for entry in catalog.values():
			if entry.chassis == pair:
				var seat: int = entry.numbers.find(float(number))
				if seat >= 0:
					car.kit = Cockpit.new(car, circuit, false, pair, number, seat, shared)
				break
	return car


static func follow(camera: Camera3D, body: Transform3D, onboard: bool):
	var forward := body.basis.x
	var up := body.basis.y
	if onboard:
		camera.position = body.origin + forward * .88 + up * 1.12
		camera.look_at(camera.position + forward * 20 - up * 1.65, up)
	else:
		camera.position = body.origin - forward * 8.8 + up * 3.
		camera.look_at(body.origin + forward * 5.5 + up * .55)


func attach(car: MeshInstance3D):
	if car.mesh == null:
		car.mesh = preload("res://art/cars/SF24Chassis.res")
	var wheels := []
	for key in ["FrontL", "FrontR", "RearL", "RearR"]:
		var front: bool = key.begins_with("Front")
		var side := -1.0 if key.ends_with("L") else 1.0
		var hub := Vector3(1.74 if front else -1.83, 0.36, side * (0.832 if front else 0.791))
		var pivot := Node3D.new()
		pivot.name = key
		car.add_child(pivot)
		for part in [key, key + "Guard"] if front else [key]:
			var mesh := MeshInstance3D.new()
			mesh.name = part
			mesh.mesh = load("res://art/cars/SF24" + part + ".res")
			var paint: ShaderMaterial = car.material_override.duplicate()
			paint.set_shader_parameter("hub", hub)
			paint.set_shader_parameter("rolling", part == key)
			mesh.material_override = paint
			pivot.add_child(mesh)
		wheels.append({"hub": hub, "pivot": pivot})
	axles[car] = wheels
	projections[car] = preload("res://replay/road.gd").RoadSample.new()


func surface_distance(center: Vector3, down: Vector3, expected := .5) -> float:
	var cell := Vector2i(floori(center.x / TILE), floori(center.z / TILE))
	var gap := INF
	for tri in surface.get(cell, []):
		var hit = Geometry3D.ray_intersects_triangle(center, down, tri[0], tri[1], tri[2])
		if hit != null:
			# At a pit merge or crossover two surfaces may share the same XZ.
			var distance := center.distance_to(hit)
			if absf(distance - expected) < absf(gap - expected):
				gap = distance
	return gap


func clearance(center: Vector3, down: Vector3) -> float:
	var gap := surface_distance(center, down, .392)
	# Outside the surveyed ribbon fall back to the fitted plane.
	return gap if gap > 0.2 and gap < 0.55 else 0.392


func present(car: MeshInstance3D, road, compound: Color, stale: bool, speed := 0.):
	var location = projections[car]
	var i: int = location.station
	var j: int = location.neighbor
	var f: float = location.weight
	var s := lerpf(stations[i], stations[j], f)
	var yaw := lerpf(headings[i], headings[j], f)
	if absi(i - j) > 1:
		# The two ends of the lap are adjacent on the road.
		var last := lap_size - 1
		var wrap: float = road.line[last].distance_to(road.line[0])
		s = stations[last] + wrap * (f if i == last else 1.0 - f)
		yaw = headings[last]
	var k := lerpf(curvature(road, i), curvature(road, j), f)
	var station := lerpf(i, j, f) if absi(i - j) == 1 else float(i)
	animate_wheels(car, s, yaw, k, compound, stale, station, speed)


func animate_wheels(
	car: MeshInstance3D,
	s: float,
	yaw: float,
	k: float,
	compound: Color,
	stale: bool,
	station := -1.,
	speed := 0.
):
	for axle in axles[car]:
		var hub: Vector3 = axle.hub
		var pivot: Node3D = axle.pivot
		var steer := atan(3.57 * k / maxf(0.42, 1.0 + hub.z * k)) if hub.x > 0 else 0.0
		pivot.rotation.y = clampf(steer, -0.8, 0.8)
		pivot.position = hub + Vector3.UP * (RADIUS - clearance(car.transform * hub, -car.basis.y))
		var phase := -fposmod((s + hub.z * yaw) / RADIUS, TAU)
		for part in pivot.get_children():
			part.material_override.set_shader_parameter("spin", phase)
			part.material_override.set_shader_parameter("compound", compound)
			part.material_override.set_shader_parameter("stale", stale)
	if car is Body and car.kit:
		car.kit.present(s if station < 0. else station, speed, stale)


static func water(car: MeshInstance3D, value: float):
	car.material_override.set_shader_parameter("body_water", value)
	if car is Body and car.kit:
		car.kit.water(value)


func curvature(road, index: int) -> float:
	var a: int = road.shift(index, -2)
	var b: int = road.shift(index, 2)
	var delta: float = road.tangent(a).signed_angle_to(road.tangent(b), Vector3.UP)
	var span: float = road.line[a].distance_to(road.line[b])
	return delta / maxf(span, 0.5)
