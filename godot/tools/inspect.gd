extends SceneTree
## Offline inspection only. Fit a car to the authored road as a physical scale
## reference. Never start playback, connect an account or create a replay view.
var viewer
var race
var camera: Camera3D
var car: MeshInstance3D
var folder: String
var captures := {}
var errors := []
var largest_gap := 0.0
var contacts := 0
var modes: PackedStringArray
var stride := 1
var quality := 3


func _initialize():
	run.call_deferred()


func run():
	var args := OS.get_cmdline_user_args()
	if args.size() < 2 or DisplayServer.get_name() == "headless":
		push_error(
			"Use a graphics driver and pass -- SESSION OUTPUT [STRIDE] [MODES] [QUALITY] [REPORT] [YEAR]"
		)
		quit(1)
		return
	var id := int(args[0])
	folder = args[1]
	stride = maxi(1, int(args[2])) if args.size() >= 3 else 1
	modes = (args[3] if args.size() >= 4 else "onboard,chase,director,corner,pit,preset").split(",")
	if args.size() >= 5:
		quality = clampi(int(args[4]), 1, 3)
	var manifest := args[5] if args.size() >= 6 else "inspection.json"
	if not manifest.is_valid_filename() or manifest.get_extension() != "json":
		push_error("Expected a JSON report filename")
		quit(1)
		return
	if not folder.is_absolute_path() or DirAccess.make_dir_recursive_absolute(folder) != OK:
		push_error("Expected an absolute output directory")
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	var year := int(args[6]) if args.size() >= 7 else 2024
	if id != viewer.Venues.MONACO:
		viewer.load_city(id, {}, year)
	viewer.set_quality(quality)
	viewer.hud.visible = false
	race = viewer.race
	camera = viewer.tour_camera
	race.build_models({16: {"teamName": "Ferrari", "color": "#dc0000"}})
	car = race.models[16]
	car.visible = true
	var road = race.road
	var lap: int = road.main_size
	var total: int = road.line.size()
	var survey := {}
	if id in viewer.Venues.RACES:
		survey = viewer.Venues.survey(id)
	var width: float = survey.get("passing_width", 0.)
	var bounds: Array = survey.get("service_bounds", [0, 0])
	var passing := [0.] if width <= 0. else [-width, 0., width]
	var service := [0.] + Array(survey.get("service_offsets", []))
	var cuts := []
	for i in total:
		if i == 0 or i == lap or race.shots[i] != race.shots[i - 1]:
			cuts.append(i)
		var offsets := passing if i < lap else [0.]
		if i - lap >= bounds[0] and i - lap < bounds[1]:
			offsets = service
		for offset in offsets:
			place(i, offset)
			for axle in race.vehicle.axles[car]:
				# Check all four wheel centers against the exported triangles,
				# including the vehicle renderer's independent suspension travel.
				var d: float = race.vehicle.surface_distance(
					car.transform * axle.pivot.position, -car.basis.y, race.vehicle.RADIUS
				)
				var delta := absf(d - race.vehicle.RADIUS)
				contacts += 1
				if not is_finite(d) or delta > .035:
					errors.append([i, offset, axle.pivot.name, str(d)])
				elif delta > largest_gap:
					largest_gap = delta
	cuts.append(total)
	Engine.max_fps = 0
	for i in 6:
		await process_frame
	for mode in modes:
		captures[mode] = []
		car.visible = mode != "preset"
		viewer.screens.modes[0] = "onboard" if mode == "onboard" else "chase"
		if mode == "preset":
			for i in viewer.presets.size():
				viewer.select_view(i)
				await snap(mode, i, 3)
		elif mode == "corner":
			camera.near = .09
			for marker in viewer.landmarks:
				var i := int(marker[0])
				place(i)
				camera.position = car.position + Vector3.UP * 49 - car.basis.x * 31
				camera.look_at(car.position, Vector3.UP)
				camera.fov = 79.
				await snap(mode, i, 2)
		elif mode == "director":
			for k in cuts.size() - 1:
				var i := floori((cuts[k] + cuts[k + 1] - 1) * .5)
				place(i)
				race.direct(0, car)
				var cam: Camera3D = viewer.screens.cameras[0]
				camera.transform = cam.transform
				camera.near = cam.near
				camera.fov = cam.fov
				await snap(mode, i, 2)
		elif mode in ["pit", "onboard", "chase"]:
			var pit := mode == "pit"
			var end := total if pit else lap
			var samples := range(lap if pit else 0, end, stride)
			if pit and not samples.is_empty() and samples[-1] != end - 1:
				samples.append(end - 1)
			for i in samples:
				place(i)
				race.track(camera, car, "chase" if pit else mode, 0)
				await snap(mode, i)
		else:
			push_error("Unknown capture mode " + mode)
			quit(1)
			return
		print(mode, " ", captures[mode].size(), " frames")
	var report := {
		"venue": id,
		"year": year,
		"architecture": viewer.architecture,
		"lap": lap,
		"pit": total - lap,
		"stride": stride,
		"quality": quality,
		"lap_offsets": passing,
		"service_bounds": bounds,
		"service_offsets": service,
		"wheel_checks": contacts,
		"max_contact_error_m": largest_gap,
		"defects": errors,
		"shots": cuts.size() - 1,
		"frames": captures,
		"corners": viewer.landmarks.size(),
		"lenses": viewer.presets.size(),
		"size": [root.size.x, root.size.y]
	}
	var file := FileAccess.open(folder.path_join(manifest), FileAccess.WRITE)
	if file == null:
		push_error("Could not write the inspection report")
		quit(1)
		return
	file.store_string(JSON.stringify(report))
	file.close()
	print("Wheel contacts ", contacts, ", failures ", errors.size(), ", max residual ", largest_gap)
	quit(0 if errors.is_empty() else 1)


func place(i: int, lateral := 0.):
	var p: Vector3 = race.road.line[i]
	var f: Vector3 = race.road.tangent(i)
	var side := f.cross(Vector3.UP).normalized()
	lateral = race.road.estimated_shift(i, lateral)
	car.transform = Transform3D(
		Basis(f, side.cross(f), side), p + side * lateral + Vector3.UP * .032
	)
	var projection = race.projections[car]
	projection.station = i
	projection.neighbor = i
	projection.weight = 0.
	race.vehicle.present(car, race.road, Color.WHITE, false)
	viewer.scenery.present(float(i) / viewer.TOUR_RATE)


func snap(mode: String, station: int, warmup := 0):
	viewer.scenery.expose(camera)
	for k in warmup:
		await process_frame
	await RenderingServer.frame_post_draw
	var path := folder.path_join("%s-%05d.jpg" % [mode, station])
	if root.get_texture().get_image().save_jpg(path, .94) != OK:
		push_error("Capture failed " + path)
		quit(1)
		return
	captures[mode].append(station)
