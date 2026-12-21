extends SceneTree
## Offline A/B film recorder. Supply an empty directory in F1_GP_CAPTURE.
## Pass --profile-study to time drawing without JPEG encoding or readback.
const Takes = preload("res://benchmark/takes.gd")
const Review = preload("res://benchmark/study.gd")
const VIEWS := ["pod", "drive", "chase"]
# Camera cuts in source seconds. Identical edit points in the two passes.
const CUTS := [
	[[9.6, 0], [15.6, 1]],
	[[9.6, 0], [15.6, 2]],
	[[50., 2], [54.6, 1]],
	[[24.4, 1], [28.6, 0]],
	[[37., 0], [43.4, 1]],
	[[50.6, 1], [55.4, 0]],
	[[84., 2], [87.2, 0]]
]
var study: Review
var out := OS.get_environment("F1_GP_CAPTURE")
var profile := false
var forced := -1


func _initialize():
	run.call_deferred()


func capture(sequence: String, n: int) -> bool:
	var destination := out.path_join(sequence)
	if not profile:
		if DirAccess.dir_exists_absolute(destination):
			printerr("Already recorded ", sequence)
			return false
		if DirAccess.make_dir_recursive_absolute(destination) != OK:
			return false
	var take := study.shot
	var frames := roundi((take.end - take.start) / Review.FRAME)
	var angle := -1
	var durations := PackedInt64Array()
	var tick := 0
	for i in frames:
		var t := take.start + Review.FRAME * i
		var next: int = CUTS[n][0][1] if t < CUTS[n][1][0] else CUTS[n][1][1]
		if forced >= 0:
			next = forced
		if angle != next:
			angle = next
			study.change_view(next)
			study.seek(t)
			for warmup in 20 if profile else 6:
				await RenderingServer.frame_post_draw
			tick = Time.get_ticks_usec()
		study.seek(t)
		await RenderingServer.frame_post_draw
		if profile:
			var now := Time.get_ticks_usec()
			durations.append(now - tick)
			tick = now
		else:
			var image := root.get_texture().get_image()
			if image.save_jpg(destination.path_join("%05d.jpg" % i), .98) != OK:
				return false
	if profile:
		durations.sort()
		print(
			(
				"%s • median %.2f ms • p95 %.2f ms"
				% [sequence, durations[frames / 2] * .001, durations[floori(.95 * frames)] * .001]
			)
		)
	else:
		print(sequence, " • ", frames, " frames at ", 1. / Review.FRAME, " Hz")
	return true


func run():
	var args := OS.get_cmdline_user_args()
	profile = "--profile-study" in args
	if not "--visual-study" in args or (not profile and not out.is_absolute_path()):
		printerr("Set F1_GP_CAPTURE and launch with -- --visual-study")
		quit(2)
		return
	var selected := 0
	for option in args:
		if option.begins_with("--rig="):
			forced = VIEWS.find(option.get_slice("=", 1))
			if forced < 0:
				printerr("Use --rig=pod, --rig=drive or --rig=chase")
				quit(2)
				return
		if option.begins_with("--take="):
			selected = int(option.get_slice("=", 1))
			if selected < 1 or selected > Takes.TAKES.size():
				printerr("Take must be in 1–7")
				quit(2)
				return
	var viewer = load("res://main.tscn").instantiate()
	root.add_child(viewer)
	Engine.max_fps = 0
	study = viewer.get_node("VisualReview")
	study.playing = false
	study.ui.hide()
	for n in Takes.TAKES.size():
		if selected and selected != n + 1:
			continue
		study.select(n)
		for pass_name in ["A", "B"]:
			study.compare(pass_name == "B")
			if not await capture("take%02d-%s" % [n + 1, pass_name], n):
				printerr("Could not capture ", n + 1, " ", pass_name)
				quit(1)
				return
	viewer.free()
	await process_frame
	quit()
