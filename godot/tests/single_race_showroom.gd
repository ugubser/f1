extends "single_race.gd"
## Render every garage preview in one loaded city. Run with a window and
## -- --drive Miami. F1_GP_CAPTURE optionally saves each full setup screen.
var folder := OS.get_environment("F1_GP_CAPTURE")


func choose(d, action: String):
	d.panel.queue_redraw()
	await RenderingServer.frame_post_draw
	var key := "start/" + action
	check(d.panel.buttons.has(key), "Missing " + action)
	if not d.panel.buttons.has(key):
		return
	var point: Vector2 = d.panel.buttons[key].get_center()
	check(d.panel.hit_test(point) == key, "Blocked " + action)
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = down
		event.position = d.panel.get_viewport_transform() * point
		Input.parse_input_event(event)
		Input.flush_buffered_events()


func run():
	if DisplayServer.get_name() == "headless":
		push_error("Preview checks require a window")
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	var d = viewer.drive
	if not d or not d.menu.opened:
		push_error("Use -- --drive Miami")
		quit(1)
		return
	d.controls.select(-1)
	d._notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
	var city = viewer.city
	var original := int(d.number)
	await process_frame
	await choose(d, "single")
	for id in Catalog.entries:
		var slug: String = Catalog.entries[id].slug
		var roster := Roster.new(id)
		var rendered := {}
		await choose(d, "circuit")
		await choose(d, "pick/%d" % id)
		for spec in roster.grid:
			seats += 1
			var n := int(spec.number)
			prefix = "%s %s #%d · " % [slug, spec.code, n]
			await choose(d, "driver")
			await choose(d, "pick/%d" % n)
			await process_frame
			await RenderingServer.frame_post_draw
			var garage = d.menu.garage
			check(d.menu.draft.roster.id == id and d.menu.draft.number == n, "Driver selection")
			check(viewer.city == city and d.number == original and d.paused, "Run changed")
			check(garage.vehicle.circuit == id and garage.vehicle.axles.size() == 1, "Preview city")
			check_art(garage.model, spec)
			var image: Image = garage.get_texture().get_image()
			var rect := image.get_used_rect()
			check(rect.size.x > 600 and rect.size.y > 150, "Empty preview")
			check(
				Rect2i(Vector2i.ONE, image.get_size() - Vector2i(2, 2)).encloses(rect),
				"Clipped car"
			)
			var stamp := hash(image.get_data())
			check(not rendered.has(stamp), "Repeated preview")
			rendered[stamp] = n
			if folder:
				var target := folder.path_join("%s-%d.webp" % [slug, n])
				check(root.get_texture().get_image().save_webp(target, true, .95) == OK, "Capture")
		print(slug, " • ", rendered.size(), " distinct cars")
	check(not viewer.race.api.active and not viewer.race.api.generation, "Recording fetched")
	viewer.queue_free()
	await process_frame
	await process_frame
	print("Showroom • %d seats • %d checks • %d failures" % [seats, checks, failures])
	quit(int(failures != 0))
