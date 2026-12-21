extends RefCounted
## A close body reuses the original material and articulated wheels. Godot
## selects the level of detail separately for each camera and mirror.
const Venues = preload("res://venues.gd")
const TRIM = preload("res://visuals/trim.gdshader")
const PARTS := ["coaming", "lid", "yoke"]
const NEAR := 55.
var car: MeshInstance3D
var baseline: Mesh
var cutaway: ArrayMesh
var root := Node3D.new()
var parts: Array[MeshInstance3D] = []
var blades: Array[MeshInstance3D] = []
var front: Node3D
var scarlet: bool


func _init(
	model: MeshInstance3D,
	circuit: int,
	wet: bool,
	pair := "",
	number := 0,
	seat := -1,
	shared := {}
):
	car = model
	baseline = car.mesh
	if not shared.has(baseline):
		shared[baseline] = cut(baseline)
	cutaway = shared[baseline]
	front = car.get_node("FrontL")
	var study := pair.is_empty()
	var night: bool = car.material_override.get_shader_parameter("night")
	scarlet = (
		(study and circuit == Venues.MONACO) or pair == "16-55" or pair.begins_with("ferrari-")
	)
	var art := "res://art/cockpit/" + pair + ".png"
	# Keep the original three full-resolution camera liveries for their
	# specific meetings. Do not transfer an event helmet to a teammate.
	if (
		study
		or (pair == "16-55" and number == 16 and circuit == Venues.MONACO)
		or (pair == "4-81" and number == 4 and circuit in [Venues.MONZA, Venues.SINGAPORE])
	):
		var style := "scarlet" if scarlet else ("violet" if night else "papaya")
		art = "res://benchmark/art/" + style + ".png"
		seat = -1
	var enamel := load(art)
	root.name = "Cockpit"
	car.add_child(root)
	if not study:
		car.visibility_range_begin = NEAR
		var shell := MeshInstance3D.new()
		shell.name = "Shell"
		shell.mesh = cutaway
		shell.material_override = car.material_override
		root.add_child(shell)
		shell.visibility_parent = shell.get_path_to(car)
	for i in PARTS.size():
		var part := MeshInstance3D.new()
		part.name = PARTS[i]
		part.mesh = load("res://art/cockpit/" + PARTS[i] + ".res")
		var mat := ShaderMaterial.new()
		mat.shader = TRIM
		mat.set_shader_parameter("enamel", enamel)
		mat.set_shader_parameter("kind", i)
		mat.set_shader_parameter("seat", seat)
		mat.set_shader_parameter("scarlet", scarlet)
		mat.set_shader_parameter("night", night)
		mat.set_shader_parameter("monza", circuit == Venues.MONZA)
		mat.set_shader_parameter("monaco", circuit == Venues.MONACO)
		mat.set_shader_parameter("body_water", 1. if wet else 0.)
		part.material_override = mat
		parts.append(part)
		root.add_child(part)
		if not study:
			part.visibility_parent = part.get_path_to(car)
	parts[2].position = Vector3(.267, .689, 0.)
	for side in [-1, 1]:
		var axle := "FrontL" if side < 0 else "FrontR"
		var guard := car.get_node(axle + "/" + axle + "Guard") as MeshInstance3D
		var blade := MeshInstance3D.new()
		blade.name = "Deflector"
		if not shared.has(side):
			shared[side] = deflector(side)
		blade.mesh = shared[side]
		blade.material_override = guard.material_override
		guard.add_child(blade)
		if not study:
			blade.visibility_parent = blade.get_path_to(car)
		blades.append(blade)
	present(0., 0.)


# The inner compound stripe and guard turn with the hub but do not spin.
# Share one indexed surface per side. The paint shader reads alpha 0 as
# solid carbon and .5 as the current tyre colour, including during service.
static func deflector(side: int) -> ArrayMesh:
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	var first := 0
	# Start and end angle, two radii and distances inboard of the hub.
	for band in [
		[-PI, PI, .316, .332, .162, .157, Color(1., 1., 1., .5)],
		[-.831, 1.01, .353, .378, .167, .167, Color("22252e00")],
		[-.827, 1.01, .378, .378, .168, .1, Color("2c2f3600")],
		[-.80, .67, .38, .38, .114, .104, Color("f2f3f300")],
		[-.826, -.80, .38, .38, .164, .105, Color("ebf0fa00")]
	]:
		mesh.set_color(band[6].srgb_to_linear())
		for i in 81:
			var a := lerpf(band[0], band[1], i / 80.)
			var radial := Vector3(sin(a), cos(a), 0.)
			var inward := Vector3.FORWARD * side
			mesh.set_normal(radial if band[2] == band[3] else inward)
			for j in 2:
				mesh.add_vertex(radial * band[2 + j] + inward * band[4 + j])
			if i > 0:
				for k in [0, 1, 2, 2, 1, 3]:
					mesh.add_index(first + 2 * (i - 1) + k)
		first += 162
	return mesh.commit()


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


func water(value: float):
	for part in parts:
		part.material_override.set_shader_parameter("body_water", value)


func present(s: float, speed: float, stale := false):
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
		part.material_override.set_shader_parameter("stale", stale)
	parts[2].material_override.set_shader_parameter("pace", smoothstep(8., 85., speed))
