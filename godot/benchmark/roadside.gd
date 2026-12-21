extends Node3D
## Geometry attached to surveyed road cross sections. All strips share one
## batch, as do all sign faces. Nothing is attached to the camera.
const Takes = preload("res://benchmark/takes.gd")
const WHITE := Color("f3f3e8")
const BLACK := Color("191a21")
const STEEL := Color("777f84")
var road
var paint := SurfaceTool.new()
var graphics := SurfaceTool.new()
var tiles: Dictionary
var markers := {}


func _init(host):
	road = host.race.road
	var directory := "res://art/%s/" % host.venue.slug
	if host.race.circuit != Takes.MONACO:
		tiles = JSON.parse_string(FileAccess.get_file_as_string(directory + "boards.json"))
	paint.begin(Mesh.PRIMITIVE_TRIANGLES)
	graphics.begin(Mesh.PRIMITIVE_TRIANGLES)
	match host.race.circuit:
		Takes.MONZA:
			monza()
		Takes.MONACO:
			monaco()
		Takes.SINGAPORE:
			anderson()
	bake(paint)
	if host.race.circuit != Takes.MONACO:
		bake(graphics, load(directory + "boards.png"))


func bake(tool: SurfaceTool, atlas: Texture2D = null):
	var material := StandardMaterial3D.new()
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.albedo_texture = atlas
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.roughness = .74
	material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var mesh := MeshInstance3D.new()
	mesh.mesh = tool.commit()
	mesh.material_override = material
	add_child(mesh)


func at(i: int, right: float, height: float) -> Vector3:
	var across: Vector3 = road.tangent(i).cross(Vector3.UP).normalized()
	return road.line[i] + across * right + Vector3.UP * height


func panel(a: Vector3, b: Vector3, h: float, color: Color, tile := ""):
	var vertical := Vector3.UP * h
	var points := [a, b, b + vertical, a + vertical]
	var tool := graphics if tile else paint
	var uv: Array = tiles[tile] if tile else [0., 0., 0., 0.]
	var normal := (b - a).cross(Vector3.UP).normalized()
	for j in [0, 2, 1, 0, 3, 2]:
		tool.set_normal(normal)
		tool.set_color(color)
		if tile:
			var u: float = uv[0] + (uv[2] if j == 1 or j == 2 else 0.)
			tool.set_uv(Vector2(u, uv[1] + (uv[3] if j < 2 else 0.)))
		tool.add_vertex(points[j])


func stripe(i: int, x: float, end: float, color: Color):
	var points := [at(i, x, .023), at(i + 1, x, .023), at(i + 1, end, .023), at(i, end, .023)]
	for j in [0, 1, 2, 0, 2, 3]:
		paint.set_color(color)
		paint.set_normal(Vector3.UP)
		paint.add_vertex(points[j])


func sign_at(i: int, r: float, tile: String, w := 1.28, h := .66):
	var left := at(i, r - w * .5, .14)
	var right := at(i, r + w * .5, .14)
	panel(left, right, h, WHITE, tile)
	var back: Vector3 = road.tangent(i) * .082
	panel(right + back, left + back, h, WHITE)
	panel(left + back, left, h, WHITE)
	panel(right, right + back, h, WHITE)
	for ratio in [.19, .81]:
		var p := left.lerp(right, ratio) + back * .5 - Vector3.UP * .65
		panel(p, p + (right - left) * .035, .72, STEEL)
	markers[tile] = [left, right + Vector3.UP * h]


func monza():
	# Left markers are already in the native mesh. Complete the opposite
	# verge before T1 using the same atlas, heights and surveyed stations.
	sign_at(720, 8.74, "distance")
	sign_at(770, 8.78, "hundred")
	# At 0:14.5 the 50 is only on the left. A wide black panel faces
	# oncoming cars from the opposite side, in front of the yellow wall.
	sign_at(820, 10.6, "bridge", 4.96, .94)
	banking()


func banking():
	# Dark inner faces and expansion seams inside the existing 19 m box.
	# The inboard rails follow the sealed apron, leaving the service paths
	# and the original retaining walls of the banking behind them.
	for side in [-1, 1]:
		for i in range(3446, 3590):
			var x := rail(i, side)
			var y := rail(i + 1, side)
			if i >= 3528 and i < 3548:
				var stone := Color("595952") if i % 4 else Color("555752")
				panel(at(i, x, -.1), at(i + 1, y, -.1), 5.55, stone)
				if i in [3528, 3547]:
					var end := i if i == 3528 else i + 1
					panel(at(end, x, -.1), at(end, 9.9 * side, -.1), 5.55, stone)
			elif side < 0 and i >= 3519 and i < 3528:
				panel(at(i, x, -.1), at(i + 1, y, -.1), 1.24, Color("285148"))
			else:
				flutes(i, side, x, y)
				if i % 2 == 0:
					var post := at(i, x + side * .06, -.1)
					panel(post, post + road.tangent(i) * .08, 1.13, STEEL)
			if side > 0:
				stripe(i, 6.06, 9.25, Color("343536"))


static func rail(i: int, side: int) -> float:
	var edge := 6.74 if side > 0 else 7.18
	var flare := 1. - smoothstep(3446., 3474., i) + smoothstep(3561., 3590., i)
	return side * (edge + 2.77 * flare)


func flutes(i: int, side: int, a: float, b: float):
	# Fold three horizontal ribs out of the same continuous steel sheet.
	var prev := at(i, a, .078)
	var end := at(i + 1, b, .078)
	for rib in 3:
		for fold in [[.13, .075], [.21, .075], [.32, 0.]]:
			var rise: float = .078 + .32 * rib + fold[0]
			var next := at(i, a - side * fold[1], rise)
			var far := at(i + 1, b - side * fold[1], rise)
			var normal := (end - prev).cross(next - prev).normalized() * side
			for p in [prev, next, end, next, far, end]:
				paint.set_color(Color("484e50") if fold[0] != .32 else Color("8c9393"))
				paint.set_normal(normal)
				paint.add_vertex(p)
			prev = next
			end = far


func monaco():
	add_child(preload("res://benchmark/loggias.gd").new())
	# Pedestrian crossing downhill from Mirabeau and the short green
	# street markings to the right of the interrupted white line.
	for k in range(-5, 6):
		for i in range(1145, 1149):
			stripe(i, k * .86 - .24, k * .86 + .24, Color("dfddd0"))
	for i in range(1151, 1189):
		if i % 4 < 2:
			stripe(i, 3.4, 4.42, Color("408c73"))
	# The harbour side of the tunnel runs red below the openings.
	for i in range(1480, 1810):
		var color := Color("ce3727") if i % 5 else Color("b82c1e")
		panel(at(i, -5.08, .018), at(i + 1, -5.08, .018), .91, color)
		panel(at(i, -5.08, .92), at(i + 1, -5.08, .92), .09, Color("f36135"))


func anderson():
	# Eight-station samples of the right wall from the Singapore land
	# survey. The carriageway is narrower than the truss opening.
	var edge := [
		5.71,
		5.57,
		5.12,
		4.75,
		4.61,
		4.51,
		4.44,
		4.43,
		4.46,
		4.50,
		4.55,
		4.63,
		4.74,
		4.89,
		5.06,
		5.27,
		5.53,
		5.83,
		6.18,
		6.56
	]
	for k in range(2, 19):
		var first := 2770 + k * 8
		for j in [0, 4]:
			var a := lerpf(edge[k], edge[k + 1], j * .125)
			var b := lerpf(edge[k], edge[k + 1], (j + 4) * .125)
			var i: int = first + j
			panel(at(i + 4, b - .14, .023), at(i, a - .14, .023), 1., Color("443442"), "computer")
			if i < 2862:
				panel(at(i + 4, b + .03, 1.), at(i, a + .03, 1.), 2.67, BLACK)
				panel(at(i + 4, b + .03, 3.67), at(i, a + .03, 3.67), .035, STEEL)
	for i in range(2856, 2929):
		stripe(i, 2.31, 2.41, WHITE)
