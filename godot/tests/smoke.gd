extends SceneTree
## Run with --script tests/smoke.gd. Pass a capture directory after -- with a graphics driver.
var failures := 0


func check(condition: bool, message: String):
	if not condition:
		push_error(message)
		failures += 1


func _initialize():
	run.call_deferred()


func press(viewer, code: Key):
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	viewer._unhandled_input(event)


# Check the actual packed transforms against the road and the bank after
# Fairmont. Only a graphical driver retains MultiMesh instance transforms.
func check_planting(viewer, roots: PackedVector3Array):
	var road = viewer.race.road
	var slope := AABB(Vector3(158, 7, -186), Vector3(32, 16, 37))
	var faces := PackedVector3Array()
	for item in viewer.get_node("MonteCarlo").get_children():
		if (
			item is MeshInstance3D
			and item.name.begins_with("City")
			and item.get_aabb().intersects(slope)
		):
			faces.append_array(item.mesh.get_faces())
	var ground := TriangleMesh.new()
	check(ground.create_from_faces(faces), "Missing bank at Portier")
	var tested := 0
	for p in roots:
		var cell: Vector2i = road.cell_at(p)
		for x in range(-1, 2):
			for z in range(-1, 2):
				for i in road.cells.get(cell + Vector2i(x, z), []):
					var delta: Vector3 = p - road.line[i]
					var clearance := 5.35 if i < road.main_size else 3.15
					check(
						Vector2(delta.x, delta.z).length() >= clearance, "Tree above road at %s" % p
					)
		if slope.has_point(p):
			tested += 1
			var hit := ground.intersect_segment(p + Vector3.UP * 2.0, p - Vector3.UP * 0.05)
			check(not hit.is_empty(), "Unsupported tree on the descent at %s" % p)
	check(tested >= 20, "Missing foliage on the bank after Fairmont")


func run():
	var viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	await process_frame
	var args := OS.get_cmdline_user_args()
	var graphics := DisplayServer.get_name() != "headless"
	if not graphics and not args.is_empty():
		push_error("Rendering screenshots requires a graphics driver")
		quit(1)
		return
	check(viewer.path.size() == 3277, "Incomplete tour")
	check(viewer.presets.size() == 14, "Missing viewpoint")
	var scenery = viewer.scenery
	check(scenery.enabled, "Scenery disabled by default")
	check(scenery.guests.size() >= 6, "Missing animated visitors")
	var pano: Camera3D = viewer.screens.cameras[0]
	var outside: Camera3D = viewer.screens.cameras[1]
	pano.position = viewer.path[1700]
	outside.position = viewer.path[880]
	scenery.expose(pano)
	scenery.expose(outside)
	check(
		pano.attributes.exposure_multiplier > 1.4 and outside.attributes.exposure_multiplier == 1.,
		"Pane exposure leaked"
	)
	pano.position += Vector3.UP * 15
	scenery.expose(pano)
	check(pano.attributes.exposure_multiplier == 1., "Gallery roof affected an overhead camera")
	check(viewer.race.shots.size() == viewer.race.road.line.size(), "Incomplete shot list")
	var kinds := {}
	for material in scenery.batches.values():
		var kind: int = scenery.materials.find(material)
		kinds[kind] = kinds.get(kind, 0) + 1
	check(kinds.size() == scenery.TYPES.size() and kinds.get(3) == 8, "Missing animated batches")
	var detailed := 0
	for obj in viewer.get_node("MonteCarlo").get_children():
		if obj.name.begins_with("Surfaces"):
			detailed += 1
			var surface: ShaderMaterial = obj.material_override
			for key in ["asphalt", "plaster"]:
				for suffix in ["", "_normal", "_rough"]:
					check(
						surface.get_shader_parameter(key + suffix) is Texture2D,
						"Missing scanned texture"
					)
	check(detailed > 100, "No circuit surfaces")
	var trees := 0
	var visitors := 0
	var plants := 0
	var roots := PackedVector3Array()
	check(scenery.leaves.size() == 5, "Missing textured planting")
	var invalid := 0
	for batch in viewer.get_node("MonteCarlo").get_children():
		if not batch is MultiMeshInstance3D:
			continue
		var instances: MultiMesh = batch.multimesh
		if batch.name.begins_with("Guest_"):
			visitors += instances.instance_count
			check(
				(
					batch.material_override == null
					and (
						instances.mesh.surface_get_material(0).get_shader_parameter("clothing")
						is Texture2D
					)
				),
				"Guest lost clothing"
			)
		elif batch.name.begins_with("Leaf_"):
			plants += instances.instance_count
			check(
				(
					batch.material_override == null
					and (
						instances.mesh.surface_get_material(0).get_shader_parameter("foliage")
						is Texture2D
					)
				),
				"Plant lost mask"
			)
		else:
			trees += instances.instance_count
		if graphics:
			for i in instances.instance_count:
				var pose := instances.get_instance_transform(i)
				if batch.name.begins_with("Leaf_canopy"):
					roots.append(pose.origin)
				if not pose.is_finite() or is_zero_approx(pose.basis.determinant()):
					invalid += 1
	if graphics:
		check_planting(viewer, roots)
	check(visitors >= 490 and plants >= 3961, "Missing Monaco details")
	check(trees == 82 and invalid == 0, "Incomplete planting or missing transforms")
	for i in viewer.presets.size():
		if i < 9:
			press(viewer, KEY_1 + i)
		else:
			press(viewer, KEY_I)
		check(viewer.preset == i and viewer.camera.transform.is_finite(), "Invalid preset")
		if not args.is_empty():
			await RenderingServer.frame_post_draw
			var image := root.get_texture().get_image()
			check(image.save_png(args[0] + "/view" + str(i) + ".png") == OK, "Screenshot failed")
	press(viewer, KEY_N)
	viewer._process(0.1)
	check(not scenery.enabled and scenery.seconds < 0, "Motion switch")
	for leaf in scenery.leaves + scenery.guests:
		check(not leaf.get_shader_parameter("moving"), "Leaves ignored motion switch")
	for batch in scenery.batches:
		check(batch.material_override == null, "Static mode kept an animated material")
	press(viewer, KEY_N)
	viewer._process(0.1)
	var ambient: float = scenery.seconds
	viewer._process(0.1)
	check(scenery.seconds > ambient, "Fixed camera animation")
	press(viewer, KEY_RIGHT)
	check(viewer.preset == 0, "Preset wraparound")
	var original: Transform3D = viewer.camera.transform
	var focus: Vector3 = viewer.camera.position - viewer.camera.basis.z * viewer.radius
	viewer.orbit(Vector2(12, 3))
	viewer.zoom(0.5)
	check(
		(
			viewer.free
			and focus.is_equal_approx(
				viewer.camera.position - viewer.camera.basis.z * viewer.radius
			)
		),
		"Orbit focus drift"
	)
	press(viewer, KEY_R)
	check(viewer.camera.transform.is_equal_approx(original), "Reset drift")
	for i in viewer.path.size():
		viewer.seek(i + 0.5)
		check(viewer.camera.transform.is_finite(), "Invalid camera pose at %d" % i)
		check(viewer.path[i].distance_to(viewer.path[i - 1]) < 1.1, "Discontinuous path at %d" % i)
	press(viewer, KEY_SPACE)
	viewer._process(1.0 / 24)
	check(is_equal_approx(viewer.distance, 0.5), "Loop continuity")
	press(viewer, KEY_T)
	viewer._process(1.0 / 24)
	check(is_equal_approx(viewer.distance, 2.5), "Double speed")
	press(viewer, KEY_SPACE)
	viewer._process(1.0 / 24)
	check(not viewer.playing and is_equal_approx(viewer.distance, 2.5), "Pause")
	viewer.seek(1208)
	check(viewer.tour_location() == "Fairmont", "Blender marker is out of sync")
	viewer._process(0.4)
	var phase: float = scenery.seconds
	check(is_equal_approx(phase, 1208. / viewer.TOUR_RATE), "Seek did not set tour time")
	viewer._process(0.2)
	check(scenery.seconds == phase, "Paused tour drift")
	viewer.seek(1320)
	viewer._process(0.2)
	viewer.seek(1208)
	viewer._process(0.2)
	check(scenery.seconds == phase, "Rewinding did not restore tour time")
	if not args.is_empty():
		await RenderingServer.frame_post_draw
		check(
			root.get_texture().get_image().save_png(args[0] + "/tour.png") == OK,
			"Tour screenshot failed"
		)
		var bar: Rect2 = viewer.hud.buttons.seek
		var click := InputEventMouseButton.new()
		click.position = bar.get_center()
		click.button_index = MOUSE_BUTTON_LEFT
		click.pressed = true
		viewer.hud._input(click)
		click.pressed = false
		viewer.hud._input(click)
		check(is_equal_approx(viewer.distance, 1638) and not viewer.playing, "Tour scrub")
	press(viewer, KEY_SPACE)
	viewer.zoom(0.85)
	check(viewer.free and not viewer.playing and not viewer.touring, "Manual override")
	# Isolate synthetic frame cadence from shader compilation and screenshot readbacks.
	viewer.sample_time = 0.0
	viewer.sample_frames = 0
	viewer.auto_scale = 1.0
	for i in 63:
		viewer.sample_performance(0.04)
	check(is_equal_approx(viewer.auto_scale, 0.9), "Auto never reduced resolution")
	for i in 400:
		viewer.sample_performance(1.0 / 60)
	check(is_equal_approx(viewer.auto_scale, 1.0), "Auto did not recover")
	for i in 4:
		press(viewer, KEY_G)
		check(viewer.profile == (i + 1) % 4, "Quality selection")
		var high: bool = viewer.profile == 3 and viewer.forward_plus
		check(
			viewer.env.ssr_enabled == high and viewer.env.ssil_enabled == high,
			"High renderer features"
		)
		if high:
			for port in viewer.screens.ports:
				check(
					port.scaling_3d_scale == 1.0 and viewer.env.ssao_enabled, "Native High profile"
				)
	print("Monaco checks completed, failures = ", failures)
	quit(1 if failures else 0)
