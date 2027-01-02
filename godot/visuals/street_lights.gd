extends RefCounted
## Follow the actual light housings from the Blender scene. Interpolate
## along each truss. Preserve the breaks at bridges and changes of side.
const Road = preload("res://replay/road.gd")
const Venues = preload("res://venues.gd")


static func apply(material: ShaderMaterial, road: Road, id: int):
	var height := 9.22 if id == Venues.VEGAS else 9.533
	material.set_shader_parameter("fixture_height", height)
	material.set_shader_parameter("street_lights", fixtures(road, id, height))
	if id == Venues.VEGAS:
		material.set_shader_parameter("strip_skyline", load("res://art/vegas/skyline.png"))


static func fixtures(road: Road, id: int, height: float) -> ImageTexture:
	var file := Venues.directory(id) + "drive.json"
	var survey: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file))
	var n := road.main_size
	assert(n == survey.walls_mm.size())
	var lights := PackedColorArray()
	lights.resize(n)
	lights.fill(Color.TRANSPARENT)
	for row in survey.led_banks:
		var i := int(row[0])
		var right := road.tangent(i).cross(Vector3.UP).normalized()
		# Permanent floodlights have individual mast heights. Street
		# circuits use their original constant-height overhead trusses.
		var h := float(row[2]) * .001 if row.size() > 2 else height
		var point := road.line[i] + right * (.001 * float(row[1])) + Vector3.UP * h
		lights[i] = Color(point.x, point.y, point.z, 1.)
	# The road is sampled every metre, the lamps roughly every three.
	# Never interpolate between opposite sides of the circuit.
	for i in n:
		if lights[i].a < 1.:
			continue
		for span in range(1, 5):
			var end := lights[(i + span) % n]
			if not end.a:
				continue
			var a := lights[i]
			if Vector2(a.r, a.b).distance_to(Vector2(end.r, end.b)) < span + 2.:
				for j in range(1, span):
					var sample := a.lerp(end, float(j) / span)
					sample.a = .67
					lights[(i + j) % n] = sample
			break
	return ImageTexture.create_from_image(
		Image.create_from_data(n, 1, false, Image.FORMAT_RGBAF, lights.to_byte_array())
	)
