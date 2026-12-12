extends SceneTree
## Offline conversion. The runtime loads one packed, compressed scene.


func vec(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


func read_array(file: FileAccess) -> PackedByteArray:
	return file.get_buffer(file.get_32())


func add_batch(
	root: Node3D,
	kind: String,
	mat: Material,
	verts: PackedVector3Array,
	normals: PackedVector3Array,
	colors: PackedColorArray,
	indices: PackedInt32Array,
	transforms: Array
):
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(0, mat)
	if transforms.is_empty():
		var obj := MeshInstance3D.new()
		obj.mesh = mesh
		obj.name = kind + str(root.get_child_count())
		if kind == "Lettering" or kind == "Sea":
			obj.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if kind == "Lettering":
			obj.visibility_range_end = 145
		root.add_child(obj)
		obj.owner = root
		return
	# A MultiMesh is culled as one AABB. Keep batches local to the neighbourhood.
	var cells := {}
	for pose in transforms:
		var pos := vec(pose[3])
		var cell := Vector2i(floor(pos.x / 66.0), floor(pos.z / 66.0))
		if not cells.has(cell):
			cells[cell] = []
		cells[cell].append(Transform3D(Basis(vec(pose[0]), vec(pose[2]), -vec(pose[1])), pos))
	for entries in cells.values():
		var batch := MultiMesh.new()
		batch.mesh = mesh
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.instance_count = entries.size()
		for i in entries.size():
			batch.set_instance_transform(i, entries[i])
		var instance := MultiMeshInstance3D.new()
		instance.multimesh = batch
		instance.name = kind + str(root.get_child_count())
		root.add_child(instance)
		instance.owner = root


func _initialize():
	if DisplayServer.get_name() == "headless":
		push_error("Bake using a graphics driver. Headless mode discards MultiMesh transforms.")
		quit(1)
		return
	var file := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.READ)
	if not file:
		quit(1)
		return
	var root := Node3D.new()
	root.name = "MonteCarlo"
	var surface := ShaderMaterial.new()
	surface.shader = load("res://art/architecture.gdshader")
	var sea := ShaderMaterial.new()
	sea.shader = load("res://art/water.gdshader")
	while file.get_position() < file.get_length():
		var meta = JSON.parse_string(read_array(file).get_string_from_utf8())
		var vertices := read_array(file).to_vector3_array()
		var normals := read_array(file).to_vector3_array()
		var colors := read_array(file).to_color_array()
		var indices := read_array(file).to_int32_array()
		add_batch(
			root,
			meta[0],
			sea if meta[0] == "Sea" else surface,
			vertices,
			normals,
			colors,
			indices,
			meta[1]
		)
	print("Baking ", root.get_child_count(), " draws")
	var packed := PackedScene.new()
	var err := packed.pack(root)
	if err == OK:
		err = ResourceSaver.save(packed, "res://art/monaco.scn", ResourceSaver.FLAG_COMPRESS)
	root.free()
	quit(err)
