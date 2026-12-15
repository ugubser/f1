extends SceneTree
## Check the final packed UVs as well as the source polygons checked by Blender.
const Venues = preload("res://venues.gd")
var triangles := 0
var ground := 0
var failures := 0


func check_sheet(mesh: Mesh, path: String):
	var paint: ShaderMaterial = mesh.surface_get_material(0)
	var sheet: Texture2D = paint.get_shader_parameter("panels")
	if not sheet or sheet.resource_path != path:
		push_error("Missing or incorrect event graphics for " + path)
		failures += 1
	var arrays := mesh.surface_get_arrays(0)
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var flipped := 0
	for j in range(0, indices.size(), 3):
		var a := indices[j]
		var b := indices[j + 1]
		var c := indices[j + 2]
		triangles += 1
		var normal := (vertices[b] - vertices[a]).cross(vertices[c] - vertices[a])
		if absf(normal.y) <= .85 * normal.length():
			continue
		ground += 1
		# V grows downwards. A print seen from above has opposite
		# winding in world and texture coordinates, even after clipping.
		if normal.y * (uv[b] - uv[a]).cross(uv[c] - uv[a]) >= 0.:
			flipped += 1
	if flipped:
		push_error("%d unreadable ground triangles in %s" % [flipped, path])
		failures += 1


func _initialize():
	var checked := {}
	for id in Venues.RACES:
		var venue: Dictionary = Venues.RACES[id]
		if checked.has(venue.slug):
			continue
		checked[venue.slug] = true
		var path := "res://art/%s/" % venue.slug
		var sheet := path + "boards.png"
		if not ResourceLoader.exists(sheet):
			sheet = "res://art/trackside/boards.png"
		var before := triangles
		var sections: Array = venue.sections.duplicate()
		if venue.has("rebuild"):
			sections.append_array(["classic", "modern"])
		for section in sections:
			var district: Node3D = load(path + section + ".scn").instantiate()
			for item in district.get_children():
				if item.name.begins_with("Boards"):
					check_sheet(item.mesh, sheet)
			district.free()
		if triangles == before:
			push_error("No event graphics in " + venue.slug)
			failures += 1
	print(
		(
			"%d circuits, %d printed triangles, %d on the ground, failures = %d"
			% [checked.size(), triangles, ground, failures]
		)
	)
	quit(int(failures > 0))
