extends SceneTree
## Run windowed with --drive Miami. Only the HUD receives the extra labels.
## The actual session and the input handlers see the release catalog.
const Tabs = preload("res://drive/circuit_tabs.gd")
var failures := 0
var checks := 0


func check(ok: bool, message: String):
	checks += 1
	if not ok:
		failures += 1
		push_error(message)


func _initialize():
	test.call_deferred()


func inspect(panel) -> Dictionary:
	panel.queue_redraw()
	await RenderingServer.frame_post_draw
	var tabs: Tabs = panel.tabs
	var visible := {}
	var previous := 0.
	for id in tabs.pages[tabs.page]:
		var key := "circuit/%d" % id
		var rect: Rect2 = panel.buttons[key]
		check(panel.hit_test(rect.get_center()) == key, "Overlapping click targets")
		check(rect.position.x > previous, "Buttons overlap")
		check(rect.end.x <= 458., "Version covered")
		for text in [tabs.entries[id].label, "End run?"]:
			var width: float = (
				panel.bold.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, Tabs.FONT_SIZE).x
			)
			check(width <= rect.size.x - 2., "Label clipped " + text)
		visible[id] = rect
		previous = rect.end.x
	return visible


func test():
	var viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_process(false)
	var drive = viewer.drive
	drive.controls.select(-1)
	drive.action("start/settings")
	drive.action("start/controls")
	var panel = drive.panel
	var current: int = drive.track.id
	var catalog: Dictionary = drive.Catalog.entries
	var original := await inspect(panel)
	check(original.has(current), "Current course hidden")
	var names := {}
	var all := {}
	for id in drive.Venues.RACES:
		var row: Dictionary = drive.Venues.RACES[id]
		if not names.has(row.slug):
			all[id] = {"label": row.title.capitalize()}
			names[row.slug] = true
	panel.tabs = Tabs.new(all, panel.bold, current)
	var pages: int = panel.tabs.pages.size()
	check(pages > 1, "No overflow controls")
	var start: int = panel.tabs.page
	var visited := {}
	for k in pages:
		var found := await inspect(panel)
		if k == 0:
			check(found.has(current), "Initial page")
		visited.merge(found)
		var button: Rect2 = panel.buttons["tracks/more"]
		drive.action(panel.hit_test(button.get_center()))
	check(visited.size() == all.size() and panel.tabs.page == start, "Every course reachable")
	check(viewer.drive == drive and drive.track.id == current, "Paging changed the course")
	drive.started = true
	var target: int = catalog.keys()[0]
	check(target != current, "Use --drive Miami for this test")
	drive.switch_circuit(target)
	var pending := await inspect(panel)
	check(drive.pending_circuit == target and pending.has(target), "Confirmation hidden")
	var back: Rect2 = panel.buttons["tracks/back"]
	drive.action(panel.hit_test(back.get_center()))
	check(drive.pending_circuit == 0 and viewer.drive == drive, "Paging must cancel confirmation")
	drive.action("tracks/more")
	check(await inspect(panel) == pending, "Confirmation moved a button")
	drive.action("circuit/%d" % target)
	check(viewer.drive == drive and drive.pending_circuit == target, "Single click lost run")
	drive.action("circuit/%d" % target)
	check(viewer.drive != drive and viewer.drive.track.id == target, "Second click did not switch")
	viewer.queue_free()
	await process_frame
	print(
		(
			"Circuit selection · %d names in %d pages · %d checks, %d failures"
			% [visited.size(), pages, checks, failures]
		)
	)
	quit(int(failures > 0))
