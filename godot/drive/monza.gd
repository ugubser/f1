extends "res://drive/track.gd"


## Monza 2024. The legacy surface has gravel, open roads and a distinct pit odometer.
func _init(survey: Road):
	super(survey, Venues.MONZA)


func build_surface(faces: Array):
	var limits: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string(directory + "drive.json")
	)
	# In this unbanked bake the first two triangles per station span the
	# primary road. The pit and merge triangles follow the complete lap.
	for i in length:
		var center := flat(road.line[i])
		var a: Array = faces[2 * i][0]
		var b: Array = faces[2 * i][1]
		var left := Vector2(a[0], a[2])
		var right := Vector2(b[0], b[2])
		assert(center.distance_to((left + right) * .5) < .01)
		widths.append(left.distance_to(right) * .5)
	surface = Surface.new(widths, limits)
	# The open right side is the mouth of the closed player pit route.
	for span in [Vector2i(5616, 5632), Vector2i(379, 403)]:
		for i in range(span.x, span.y):
			surface.right[i].x = INF


func spawn_axis(index: int) -> Vector2:
	# Point along the straight instead of the slight bend on pit entry.
	return points[index].direction_to(points[330]) if index == approach else direction(index)


func out_of_bounds(i: int, offset: float) -> bool:
	# The pit route and deep escape roads have no continuous course
	# projection. Recover before reaching their isolated scenery.
	if offset > 0. and ((i >= 5480 and i < 5632) or (i >= 379 and i < 661)):
		return offset > widths[i] + 3.
	return absf(offset) > widths[i] + 10.
