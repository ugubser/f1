extends SceneTree
## Offline conversion. Save independent districts. All cameras share each instance.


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
	motion: PackedVector2Array,
	detail_range: float,
	era: String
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
		obj.visibility_range_end = detail_range
		obj.name = kind + str(root.get_child_count())
		if kind == "Lettering" or kind == "Sea":
			obj.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if kind == "Lettering":
			obj.visibility_range_end = maxf(145, detail_range)
		if era:
			obj.set_meta("era", era)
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
		if era:
			instance.set_meta("era", era)
		root.add_child(instance)
		instance.owner = root


func _initialize():
	if DisplayServer.get_name() == "headless":
		push_error("Bake using a graphics driver. Headless mode discards MultiMesh transforms.")
		quit(1)
		return
	var input := OS.get_cmdline_user_args()[0]
	var venue := input.get_file().get_basename()
	var settings := {}
	for site in preload("res://venues.gd").RACES.values():
		if site.slug == venue:
			settings = site
			break
	if settings.is_empty():
		push_error("Unknown venue " + venue)
		quit(1)
		return
	var root := Node3D.new()
	root.name = venue
	var surface := ShaderMaterial.new()
	surface.shader = load("res://art/architecture.gdshader")
	var sea := ShaderMaterial.new()
	sea.shader = load("res://art/water.gdshader")
	sea.set_shader_parameter("lake", settings.has("park_sun"))
	var gum := ShaderMaterial.new()
	gum.shader = load("res://art/trackside/gum.gdshader")
	gum.set_shader_parameter("leaves", load("res://art/fairmont/canopy.png"))
	var spruce: ShaderMaterial
	var boards := ShaderMaterial.new()
	boards.shader = load("res://art/trackside/boards.gdshader")
	var panels := "res://art/%s/boards.png" % venue
	if not ResourceLoader.exists(panels):
		panels = "res://art/trackside/boards.png"
	boards.set_shader_parameter("panels", load(panels))
	var turf := ShaderMaterial.new()
	turf.shader = load("res://art/trackside/turf.gdshader")
	turf.set_shader_parameter("grass", load("res://art/trackside/sparse_grass_diff_1k.jpg"))
	turf.set_shader_parameter(
		"grass_normal", load("res://art/trackside/sparse_grass_nor_gl_1k.jpg")
	)
	for path in (
		[input] if venue != "monaco" else [input, input.get_base_dir().path_join("study.bin")]
	):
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
			if kind.begins_with("Gum_Spruce_"):
				if spruce == null:
					spruce = gum.duplicate()
					spruce.set_shader_parameter("leaves", load("res://art/trackside/spruce.png"))
				material = spruce
			elif kind.begins_with("Gum_"):
				material = gum
			elif kind == "Boards":
				material = boards
			elif kind == "Turf":
				material = turf
			elif kind.begins_with("Leaf_"):
				var leaves := ShaderMaterial.new()
				leaves.shader = load("res://art/fairmont/leaves.gdshader")
				leaves.set_shader_parameter("canopy", kind == "Leaf_canopy")
				leaves.set_shader_parameter(
					"foliage", load("res://art/fairmont/" + kind.trim_prefix("Leaf_") + ".png")
				)
				material = leaves
			elif kind.begins_with("Guest_"):
				var cloth := ShaderMaterial.new()
				cloth.shader = load("res://art/monaco/guest.gdshader")
				cloth.set_shader_parameter(
					"clothing", load("res://art/fairmont/" + kind.trim_prefix("Guest_") + ".jpg")
				)
				cloth.set_shader_parameter("marshal", kind.contains("engineer"))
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
				read_array(file).to_vector2_array() if meta[2] else PackedVector2Array(),
				meta[3] if meta.size() > 3 else 0.0,
				meta[4] if meta.size() > 4 else ""
			)
	print("Baking ", root.get_child_count(), " draws")
	if venue == "monaco":
		pair_crowds(root)
	# Partition spatial draws after pairing the two crowd meshes. A shared
	# props scene keeps every MultiMesh based on a single copy of its geometry.
	var sections := {}
	var names := ["coast", "casino", "tunnel", "port", "pits", "props"]
	if venue == "vegas":
		names = ["strip", "sphere", "paddock", "koval", "props"]
	elif venue != "monaco":
		names = ["west", "east", "north", "south", "props"]
	if settings.has("rebuild"):
		names.append_array(["classic", "modern"])
	for key in names:
		var part := Node3D.new()
		part.name = key
		sections[key] = part
	for object in root.get_children():
		var center: Vector3 = object.get_aabb().get_center()
		var key := "pits"
		if object.has_meta("era"):
			key = object.get_meta("era")
			if not settings.has("rebuild") or key not in ["classic", "modern"]:
				push_error("Unknown scenery period " + key)
				quit(1)
				return
		elif object is MultiMeshInstance3D:
			key = "props"
		elif venue == "vegas":
			key = (
				"strip"
				if center.x < -900
				else "sphere" if center.z < -900 else "paddock" if center.z > -80 else "koval"
			)
		elif venue != "monaco":
			var centers := {
				"singapore": Vector2(-680, 120),
				"baku": Vector2(-860, 320),
				"miami": Vector2(0, 110),
				"melbourne": Vector2(150, -430),
				"shanghai": Vector2(225, -410)
			}
			var offset: Vector2 = (
				Vector2(center.x, center.z)
				- centers.get(venue, settings.get("center", Vector2.ZERO))
			)
			if absf(offset.x) > absf(offset.y):
				key = "east" if offset.x > 0 else "west"
			else:
				key = "south" if offset.y > 0 else "north"
		elif object.mesh.surface_get_material(0) == sea or object.get_aabb().size.length() > 420:
			key = "coast"
		elif center.z < 125 and (center.y > 14 or center.z < -110):
			key = "casino"
		elif center.x > -130 and center.y < 18:
			key = "tunnel"
		elif center.z > 255 and center.x > -447:
			key = "port"
		elif center.z < 260:
			key = "coast"
		var parent: Node3D = sections[key]
		object.owner = null
		object.reparent(parent, false)
		object.owner = parent
	root.free()
	var result := OK
	for key in sections:
		if key in ["classic", "modern"] and not sections[key].get_child_count():
			push_error("Missing scenery for " + key)
			quit(1)
			return
		var packed := PackedScene.new()
		var err := packed.pack(sections[key])
		if err == OK:
			err = ResourceSaver.save(
				packed, "res://art/" + venue + "/" + key + ".scn", ResourceSaver.FLAG_COMPRESS
			)
		if err != OK:
			result = err
		sections[key].free()
	quit(result)


func pair_crowds(root: Node3D):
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
