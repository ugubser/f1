extends SceneTree
## Requires a graphics driver. Check actual pixels and compare the same four cameras.
var viewer
var failures := 0


func _initialize():
	run.call_deferred()


func check(value: bool, reason: String):
	if not value:
		push_error(reason)
		failures += 1


func frame(t: float) -> PackedByteArray:
	viewer.scenery.present(t)
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image().get_data()


func measure(animate: bool) -> int:
	var screens = viewer.screens
	viewer.scenery.set_enabled(animate)
	var start := 0
	const COUNT := 8
	for i in COUNT + 3:
		viewer.scenery.present(i / 24.)
		screens.dirty = true
		screens.render()
		await RenderingServer.frame_post_draw
		if i == 2:
			start = Time.get_ticks_usec()
	var ms := (Time.get_ticks_usec() - start) / 1000. / COUNT
	var calls := int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	print("Grid motion ", animate, " • ", calls, " draws • %.2f ms/frame" % ms)
	return calls


func run():
	if DisplayServer.get_name() == "headless":
		push_error("Use a graphics driver for scenery verification.")
		quit(1)
		return
	viewer = load("res://main.tscn").instantiate()
	viewer.preferences = ""
	root.add_child(viewer)
	viewer.set_quality(2)
	viewer.set_process(false)
	viewer.hud.hide()
	# Let the render targets and initial shader pipelines settle before comparing pixels.
	for i in 5:
		await frame(0)
	var screens = viewer.screens
	var views := [0, 6, 7, 8]
	for i in views.size():
		viewer.select_view(views[i])
		var camera: Camera3D = screens.cameras[i]
		camera.transform = viewer.camera.transform
		camera.fov = viewer.camera.fov
		var title: String = viewer.presets[views[i]].title
		await frame(0)
		var first := await frame(0.125)
		check(first == await frame(0.125), title + " moved during pause")
		check(first != await frame(0.78), title + " never moved")
		check(first == await frame(0.125), title + " did not rewind")
		viewer.scenery.set_enabled(false)
		var still := await frame(0.1)
		check(still == await frame(1.7), title + " moved with animation disabled")
		viewer.scenery.set_enabled(true)
	root.disable_3d = true
	screens.layout = 3
	screens.arrange(Rect2(Vector2.ZERO, root.get_visible_rect().size), 1.0)
	var off := await measure(false)
	var on := await measure(true)
	check(off > 0 and on == off, "Animation changed draw count")
	screens.suspend()
	root.disable_3d = false
	# Moving marquees, wheel capsules, Caspian water and stadium palms.
	for lenses in [[0, 1, 3, 4], [1, 2], [5], [4]]:
		viewer.act("venue")
		for i in lenses:
			viewer.select_view(i)
			for j in 4:
				await frame(0.)
			var title: String = viewer.presets[i].title
			var still := await frame(.5)
			check(still == await frame(.5), title + " kept moving on pause")
			check(still != await frame(9.), title + " has no animation")
			check(still == await frame(.5), title + " failed rewind")
			viewer.scenery.set_enabled(false)
			var off_frame := await frame(2.)
			check(off_frame == await frame(10.), title + " motion toggle")
			viewer.scenery.set_enabled(true)
	print("Scenery checks completed, failures = ", failures)
	quit(1 if failures else 0)
