extends RefCounted
## Shared close-up kit for the two 2024 chassis. The original indexed mesh,
## skin atlas and wheel pivots are never edited in place.
const Venues = preload("res://venues.gd")
const TRIM = preload("res://benchmark/trim.gdshader")
const PARTS := ["coaming", "lid", "yoke"]
var car: MeshInstance3D
var baseline: Mesh
var cutaway: ArrayMesh
var root := Node3D.new()
var parts: Array[MeshInstance3D] = []
var blades: Array[MeshInstance3D] = []
var front: Node3D
var scarlet: bool


func _init(model: MeshInstance3D, circuit: int, wet: bool):
	car = model
	baseline = car.mesh
	cutaway = cut(baseline)
	front = car.get_node("FrontL")
	scarlet = circuit == Venues.MONACO
	var night := circuit == Venues.SINGAPORE
	var style := "scarlet" if scarlet else ("violet" if night else "papaya")
	var enamel := load("res://benchmark/art/" + style + ".png")
	root.name = "Cockpit"
	car.add_child(root)
	for i in PARTS.size():
		var part := MeshInstance3D.new()
		part.name = PARTS[i]
		part.mesh = load("res://benchmark/art/" + PARTS[i] + ".res")
		var mat := ShaderMaterial.new()
		mat.shader = TRIM
		mat.set_shader_parameter("enamel", enamel)
		mat.set_shader_parameter("kind", i)
		mat.set_shader_parameter("scarlet", scarlet)
		mat.set_shader_parameter("night", night)
		mat.set_shader_parameter("wet", wet)
		part.material_override = mat
		parts.append(part)
		root.add_child(part)
	parts[2].position = Vector3(.267, .689, 0.)
	for side in [-1, 1]:
		var axle := "FrontL" if side < 0 else "FrontR"
		var guard := car.get_node(axle + "/" + axle + "Guard")
		var blade := MeshInstance3D.new()
		blade.mesh = deflector(side, wet)
		guard.add_child(blade)
		blades.append(blade)


# The hub turns with the steering. The inner compound stripe is continuous,
# so its position, like the guard's, is independent of tyre rotation.
static func deflector(side: int, wet: bool) -> ImmediateMesh:
	var mesh := ImmediateMesh.new()
	var coating := StandardMaterial3D.new()
	coating.cull_mode = BaseMaterial3D.CULL_DISABLED
	coating.vertex_color_use_as_albedo = true
	coating.vertex_color_is_srgb = true
	coating.roughness = .38
	var rubber := Color("26c779" if wet else "fa343d")
	# Start and end angle, two radii and distances inboard of the hub.
	for band in [
		[-PI, PI, .316, .332, .162, .157, rubber],
		[-.831, 1.01, .353, .378, .167, .167, Color("22252e")],
		[-.827, 1.01, .378, .378, .168, .1, Color("2c2f36")],
		[-.80, .67, .38, .38, .114, .104, Color("f2f3f3")],
		[-.826, -.80, .38, .38, .164, .105, Color("ebf0fa")]
	]:
		mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, coating)
		mesh.surface_set_color(band[6])
		for i in 81:
			var a := lerpf(band[0], band[1], i / 80.)
			var radial := Vector3(sin(a), cos(a), 0.)
			var inward := Vector3.FORWARD * side
			mesh.surface_set_normal(radial if band[2] == band[3] else inward)
			for j in 2:
				mesh.surface_add_vertex(radial * band[2 + j] + inward * band[4 + j])
		mesh.surface_end()
	return mesh


static func replaced(p: Vector3) -> bool:
	var width := absf(p.z)
	# Halo, post, helmet, instrument box and the mirror shells. Require all
	# three vertices inside the envelope to keep the chassis and mirror arms.
	if p.x > .73 and p.x < .88 and p.y > .61 and width < .168:
		return true
	if p.x > -.29 and p.x < .59 and p.y > .806 and width < .4:
		return true
	if p.x > -.30 and p.x < .16 and p.y > .55 and width < .196:
		return true
	if p.x > .20 and p.x < .365 and p.y > .575 and width < .157:
		return true
	if p.x > .49 and p.x < .64 and p.y > .54 and width < .053:
		return true
	return p.x > .31 and p.x < .46 and p.y > .69 and width > .5 and width < .77


static func cut(source: Mesh) -> ArrayMesh:
	var data := source.surface_get_arrays(0)
	var vertices: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var hidden := PackedByteArray()
	hidden.resize(vertices.size())
	for i in vertices.size():
		hidden[i] = int(replaced(vertices[i]))
	var indices: PackedInt32Array = data[Mesh.ARRAY_INDEX]
	var keep := 0
	for i in range(0, indices.size(), 3):
		if hidden[indices[i]] and hidden[indices[i + 1]] and hidden[indices[i + 2]]:
			continue
		for j in 3:
			indices[keep] = indices[i + j]
			keep += 1
	indices.resize(keep)
	data[Mesh.ARRAY_INDEX] = indices
	var result := ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
	return result


func enable(active: bool):
	root.visible = active
	for blade in blades:
		blade.visible = active
	car.mesh = cutaway if active else baseline


func remove():
	for blade in blades:
		blade.free()
	root.free()


func present(s: float, speed: float):
	if not root.visible:
		return
	var steer := front.rotation.y
	var apex := tanh(steer * 3.1)
	parts[1].position = Vector3(-.107, .744, .026 - .052 * apex)
	parts[1].rotation = Vector3(-.11 * apex, .31 * apex, -.09)
	# Positive axle yaw points left. Looking forward along local X,
	# a counterclockwise steering input has negative spindle rotation.
	var roll := clampf(-steer * 8., -3.5, 3.5)
	parts[2].basis = Basis(Vector3.BACK, -.24) * Basis(Vector3.RIGHT, roll)
	for part in parts:
		part.material_override.set_shader_parameter("station", s)
	parts[2].material_override.set_shader_parameter("pace", smoothstep(8., 85., speed))
