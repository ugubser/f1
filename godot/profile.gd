extends RefCounted
## Measure actual presentation intervals, including stalls that Godot can clamp in delta.
var samples := PackedFloat32Array()
var start_us := 0
var last_us := 0
var report := ""
var scene := ""
var running := false


func description(view) -> String:
	var layout := "Tour"
	if view.race.native:
		layout = "Expanded" if view.screens.enlarged else view.screens.NAMES[view.screens.layout]
	elif view.race.api.active:
		layout = "Map"
	var dimensions: Vector2i = view.get_window().size
	var motion := "animated" if view.scenery.enabled else "static"
	return (
		"%s · %s · %d × %d · %s · %s"
		% [
			layout,
			view.PROFILES[view.profile],
			dimensions.x,
			dimensions.y,
			motion if layout != "Map" else "2D",
			"Forward+" if view.forward_plus else RenderingServer.get_current_rendering_method()
		]
	)


func start(view):
	samples.clear()
	scene = description(view)
	report = ""
	running = true
	start_us = Time.get_ticks_usec() + 1000000
	last_us = 0


func tick(view):
	if not running:
		return
	var now := Time.get_ticks_usec()
	if (
		description(view) != scene
		or (
			view.race.api.active
			and (
				not view.race.api.loaded
				or (not view.race.api.live and not view.race.motion.state.playback.playing)
			)
		)
	):
		running = false
		report = "Interrupted. Keep playback and layout unchanged."
		return
	if now < start_us:
		return
	if last_us:
		samples.append((now - last_us) / 1000.0)
	last_us = now
	if now - start_us < 10000000 or samples.is_empty():
		return
	running = false
	samples.sort()
	var elapsed := 0.0
	for sample in samples:
		elapsed += sample
	report = (
		"%.1f FPS     %.1f ms median     %.1f ms p95"
		% [
			samples.size() * 1000. / elapsed,
			samples[samples.size() / 2],
			samples[ceili(samples.size() * 0.95) - 1]
		]
	)
	view.hud.menu.open("settings")
