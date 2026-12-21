extends MeshInstance3D
## Fairmont. Follow the six real edges of the existing balcony mesh in
## blender/monaco/build.py. Each projection meets its own slab or reveal.
const PLAN := [
	Vector2(135, -79),
	Vector2(171, -79),
	Vector2(201, -80),
	Vector2(216, -86),
	Vector2(222, -97),
	Vector2(226, -122),
	Vector2(225, -149)
]
const SHADE := Color("4e504c")
const TRIM := Color("ded9c9")
const STEEL := Color("7c827f")
const FOLIAGE := [Color("314823"), Color("4e6434"), Color("738145"), Color("667640")]
var surfaces := SurfaceTool.new()
var rng := RandomNumberGenerator.new()


func _init():
	rng.seed = 5182
	surfaces.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(1, PLAN.size()):
		var p: Vector2 = PLAN[i]
		var v: Vector2 = PLAN[i - 1] - p
		front(Vector3(p.x, 17.25, p.y), Vector3(v.x, 0., v.y))
	mesh = surfaces.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.roughness = .54
	material_override = mat
	visibility_range_end = 193.


func sheet(p: Vector3, u: Vector3, v: Vector3, color: Color):
	var normal := u.cross(v).normalized()
	for point in [p, p + v, p + u, p + u, p + v, p + u + v]:
		surfaces.set_normal(normal)
		surfaces.set_color(color)
		surfaces.add_vertex(point)


func front(start: Vector3, span: Vector3):
	var u := span.normalized()
	var n := u.cross(Vector3.UP)
	var count := roundi(span.length() / 4.25)
	var width := span.length() / count
	var up := Vector3.UP
	for level in 5:
		var slab := start + up * 3.57 * level
		var edge := slab + n * 1.945
		# Light stone fascias, dark drip grooves, recessed blind boxes and
		# brushed caps reflecting the sky above the glazed rail.
		sheet(edge, span, up * .221, TRIM)
		sheet(edge + up * .221, span, up * .036, SHADE)
		sheet(edge + up * .257, span, -n * .19, TRIM)
		sheet(slab + n * 1.802 + up * 1.094, span, up * .037, STEEL)
		sheet(slab + n * 1.802 + up * 1.131, span, -n * .083, TRIM)
		for j in count:
			var p := slab + u * width * j
			sheet(p + n * .288 + up * 2.91, u * width, up * .24, SHADE)
			sheet(p + n * .288 + up * 3.15, u * width, up * .35, Color("b2ab98"))
			# Different amounts of each shutter are visible between the piers.
			if rng.randf() < .47:
				var drops := rng.randi_range(2, 12)
				var room := p + u * .15 * width + n * .267 + up * 2.93
				for k in drops:
					sheet(room - up * .088 * k, u * width * .69, -up * .081 + n * .034, TRIM)
			if (level == 1 and j % 4 != 1) or (level > 1 and rng.randf() < .137):
				planter(p + n * 1.83 + up * .24, u, n, width)


func planter(p: Vector3, u: Vector3, n: Vector3, w: float):
	var q := p + u * .168
	var up := Vector3.UP
	var span := u * (w - .336)
	sheet(q, span, up * .32, SHADE)
	sheet(q + up * .32, span, -n * .23, STEEL)
	# Ivy hangs from the front of the trough. No floating crowns.
	for i in 74:
		var root := q + span * rng.randf() + up * .32 + n * rng.randf_range(.01, .051)
		var leaf: Color = FOLIAGE[rng.randi_range(0, 3)]
		var edge := u * rng.randf_range(.07, .18)
		sheet(root, edge, n * .13 + up * rng.randf_range(.07, .32), leaf)
		sheet(root, edge, n * .15 - up * rng.randf_range(.12, .39), leaf.darkened(.23))
