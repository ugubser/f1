extends SceneTree
## Optional capture directory after -- for a visual review on a graphics driver.
var failures := 0
var viewer


func _initialize():
	run.call_deferred()


func check(condition: bool, message: String):
	if not condition:
		push_error(message)
		failures += 1


func capture(title: String):
	if OS.get_cmdline_user_args().is_empty():
		return
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var file := OS.get_cmdline_user_args()[0].path_join(title + ".jpg")
	check(root.get_texture().get_image().save_jpg(file, .94) == OK, "Failed capture " + title)


func run():
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_quality(3)
	var race = viewer.race
	check(viewer.calendar.sites.size() == 26, "Incomplete calendar")
	var calendar = viewer.calendar
	var loop := PackedVector3Array(
		[
			Vector3.ZERO,
			Vector3(20, 0, 0),
			Vector3(20, 0, 80),
			Vector3(-40, 0, 80),
			Vector3(-40, 0, 0)
		]
	)
	var samples := []
	for p in loop:
		samples.append([0, p.x * 10., -p.z * 10.])
	samples.append([0, 35., 0.])
	var closure: Dictionary = calendar.register(loop, samples)
	check(not closure.is_empty() and closure.error < .01, "Control line counted twice")
	check(samples.size() == 6, "Changed the received lap")
	for label in ["Catalunya", "Barcelona"]:
		check(calendar.tour_id(["--tour", label]) == 9539, "Missing Barcelona alias")
	check(calendar.tour_id(["--tour", "Spielberg"]) == 9550, "Wrong Austrian circuit")
	check(calendar.tour_id(["--tour", "Silverstone"]) == 9558, "Wrong British circuit")
	check(calendar.tour_id(["--tour", "Spa-Francorchamps"]) == 9574, "Wrong Belgian circuit")
	check(calendar.tour_id(["--tour", "Hungaroring"]) == 9566, "Wrong Hungarian circuit")
	check(calendar.tour_year(["--tour", "Hungaroring", "--year", "2025"]) == 2025, "Tour year")
	check(calendar.tour_year(["--year"]) == 2024, "Default tour year")
	for label in ["Madring", "Madrid"]:
		check(calendar.tour_id(["--tour", label]) == 11369, "Wrong Madrid tour")
	check(calendar.tour_year([], 11369) == 2026, "Madrid tour season")
	for label in ["Kuala Lumpur", "Sepang"]:
		check(calendar.tour_id(["--tour", label]) == 11731, "Wrong Sepang tour")
	check(calendar.tour_year([], 11731) == 2026, "Sepang tour season")
	for title in ["Imola", "Emilia-Romagna", "Emilia Romagna", "Autodromo Enzo e Dino Ferrari"]:
		check(calendar.tour_id(["--tour", title]) == 9515, "Wrong Imola tour")
	for title in ["Jeddah", "Saudi Arabia", "Jeddah Corniche Circuit"]:
		check(calendar.tour_id(["--tour", title]) == 9480, "Wrong Jeddah tour")
	for title in ["Bahrain", "Sakhir", "Bahrain International Circuit"]:
		check(calendar.tour_id(["--tour", title]) == 9472, "Wrong Bahrain tour")
	for title in ["Abu Dhabi", "Yas Marina", "Yas Marina Circuit"]:
		check(calendar.tour_id(["--tour", title]) == 9662, "Wrong Abu Dhabi tour")
	check(calendar.tour_id(["--tour", "Lusail"]) == 9655, "Wrong Qatar tour")
	check(calendar.tour_id(["--tour", "Interlagos"]) == 9636, "Wrong São Paulo tour")
	check(calendar.tour_id(["--tour", "Mexico City"]) == 9625, "Wrong Mexico City tour")
	check(calendar.tour_id(["--tour", "Austin"]) == 9617, "Wrong Texas tour")
	check(calendar.tour_id(["--tour", "Monza"]) == 9590, "Wrong Italian circuit")
	check(calendar.tour_id(["--tour", "Zandvoort"]) == 9582, "Wrong Dutch circuit")
	check(calendar.tour_id([]) == viewer.Venues.MONACO, "Wrong default tour")
	check(calendar.tour_id(["--tour", "Shanghai"]) == 9673, "Wrong default survey")
	check(calendar.tour_id(["--tour", "Shanghai2026"]) == 11245, "Wrong second survey")
	check(calendar.tour_year([], 11245) == 2026, "Shanghai alternate season")
	check(calendar.tour_id(["--tour", "Shanghai", "--year", "2026"]) == 11245, "Shanghai 2026")
	check(calendar.tour_id(["--year", "2025", "--tour", "Shanghai"]) == 9673, "Shanghai 2025")
	check(calendar.tour_id(["--tour", "melbourne"]) == 9488, "Unrecognised offline study")
	check(
		calendar.tour_id(["--tour", "Spa"]) == calendar.sites["Spa-Francorchamps"].id, "Tour title"
	)
	var tours: Array = calendar.ids()
	check(
		tours.size() == 27 and tours.all(func(id): return id in viewer.Venues.RACES),
		"Missing native tour"
	)
	for id in tours:
		check(calendar.tour_id(["--tour", str(id)]) == id, "Incorrect survey " + str(id))
	for team in race.catalog:
		var spec = race.catalog[team]
		check(
			(
				spec.chassis == "16-55"
				or ResourceLoader.exists("res://art/cars/" + spec.chassis + ".res")
			),
			"Missing chassis " + team
		)
		for n in spec.numbers:
			var image: String = (
				("" if team.begins_with("2024") else spec.chassis + "-") + str(int(n))
			)
			check(
				ResourceLoader.exists("res://art/cars/" + image + ".png"), "Missing livery " + image
			)
	viewer.hud.visible = false
	for id in tours:
		if id in viewer.Venues.RACES:
			continue
		viewer.load_city(id)
		check(
			viewer.city.get_child_count() >= 4 and viewer.path.size() > 1500,
			"Missing scene " + str(id)
		)
		check(race.road.line.size() == race.shots.size(), "Invalid director coverage")
		check(race.road.main_size < race.road.line.size(), "No pit trace at %d" % id)
		var vehicle = preload("res://replay/vehicle.gd").new(race.road, "", race.faces)
		for i in range(0, race.road.line.size(), 5):
			var q: Vector3 = race.road.line[i] + Vector3.UP * .5
			if absf(vehicle.surface_distance(q, Vector3.DOWN) - .5) > .09:
				check(
					false,
					(
						"Road contact %d at %d depth %.3f"
						% [id, i, vehicle.surface_distance(q, Vector3.DOWN)]
					)
				)
				break
		print(id, " ", viewer.venue.title, " ", viewer.path.size())
		viewer.seek(30)
		await capture(str(id))
		viewer.select_view(5)
		await capture(str(id) + "air")
	# A fully native calendar no longer loads a converted venue in the loop above.
	viewer.load_city(tours.back())
	check(race.circuit == tours.back(), "Last tour did not load")
	viewer.act("venue")
	check(
		race.circuit == tours.front() and race.circuit == viewer.Venues.MONACO,
		"Calendar did not cycle"
	)
	print("Calendar checks completed, failures = ", failures)
	quit(1 if failures else 0)
