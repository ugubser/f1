extends SceneTree


func read(file: FileAccess) -> PackedByteArray:
	return file.get_buffer(file.get_32())


func _initialize():
	var directory := OS.get_cmdline_user_args()[0]
	for name in DirAccess.get_files_at(directory):
		if not name.ends_with(".bin"):
			continue
		var file := FileAccess.open(directory.path_join(name), FileAccess.READ)
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = read(file).to_vector3_array()
		arrays[Mesh.ARRAY_NORMAL] = read(file).to_vector3_array()
		arrays[Mesh.ARRAY_COLOR] = read(file).to_color_array()
		arrays[Mesh.ARRAY_TEX_UV] = read(file).to_vector2_array()
		arrays[Mesh.ARRAY_INDEX] = read(file).to_int32_array()
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		# Reference the shared geometry directly using the two driver numbers.
		var path := "res://art/cars/" + name.get_basename() + ".res"
		var err := ResourceSaver.save(mesh, path, ResourceSaver.FLAG_COMPRESS)
		if err != OK:
			quit(err)
			return
	quit()
