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
	transforms: Array,
	motion: PackedVector2Array
):
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = indices
	if not motion.is_empty():
		arrays[Mesh.ARRAY_TEX_UV] = motion
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	if kind.begins_with("SF24"):
		var path := "res://art/cars/" + kind + ".res"
		if ResourceSaver.save(mesh, path, ResourceSaver.FLAG_COMPRESS) != OK:
			push_error("Car conversion failed " + path)
			quit(1)
		return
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
	var input := OS.get_cmdline_user_args()[0]
	var root := Node3D.new()
	root.name = "MonteCarlo"
	var surface := ShaderMaterial.new()
	surface.shader = load("res://art/architecture.gdshader")
	var sea := ShaderMaterial.new()
	sea.shader = load("res://art/water.gdshader")
	for path in [input, input.get_base_dir().path_join("study.bin")]:
		var file := FileAccess.open(path, FileAccess.READ)
		if not file:
			push_error("Missing " + path)
			quit(1)
			return
		while file.get_position() < file.get_length():
			var meta = JSON.parse_string(read_array(file).get_string_from_utf8())
			var vertices := read_array(file).to_vector3_array()
			var normals := read_array(file).to_vector3_array()
			var colors := read_array(file).to_color_array()
			var indices := read_array(file).to_int32_array()
			var kind: String = meta[0]
			var material: Material = sea if kind == "Sea" else surface
			if kind.begins_with("Leaf_"):
				var leaves := ShaderMaterial.new()
				leaves.shader = load("res://art/fairmont/leaves.gdshader")
				leaves.set_shader_parameter("canopy", kind == "Leaf_canopy")
				leaves.set_shader_parameter(
					"foliage", load("res://art/fairmont/" + kind.trim_prefix("Leaf_") + ".png")
				)
				material = leaves
			elif kind.begins_with("Guest_"):
				var cloth := StandardMaterial3D.new()
				cloth.albedo_texture = load(
					"res://art/fairmont/" + kind.trim_prefix("Guest_") + ".jpg"
				)
				cloth.roughness = 0.82
				cloth.cull_mode = BaseMaterial3D.CULL_DISABLED
				material = cloth
			add_batch(
				root,
				meta[0],
				material,
				vertices,
				normals,
				colors,
				indices,
				meta[1],
				read_array(file).to_vector2_array() if meta[2] else PackedVector2Array()
			)
	print("Baking ", root.get_child_count(), " draws")
	# Pair the two meshes by spatial centre, independent of Blender export order.
	# Both ranges measure camera distance from the same bounding box.
	var crowds := root.find_children("Fans*", "MeshInstance3D", false)
	var seats := root.find_children("Seats*", "MeshInstance3D", false)
	assert(crowds.size() == 8 and seats.size() == crowds.size())
	for crowd in crowds:
		var bounds: AABB = crowd.get_aabb().grow(0.8)
		var matched := false
		for seat in seats:
			if seat.get_aabb().get_center().distance_to(bounds.get_center()) < 1.0:
				seat.custom_aabb = bounds
				crowd.custom_aabb = bounds
				crowd.visibility_range_end = 85
				seat.visibility_range_begin = 85
				matched = true
				break
		assert(matched)
	var packed := PackedScene.new()
	var err := packed.pack(root)
	if err == OK:
		err = ResourceSaver.save(packed, "res://art/monaco.scn", ResourceSaver.FLAG_COMPRESS)
	root.free()
	quit(err)
